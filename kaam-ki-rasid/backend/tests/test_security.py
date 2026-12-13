"""The server must stay safe and keep a live call going on demo day."""
import io
import os
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="kkr-test-"))
os.environ.pop("SARVAM_API_KEY", None)
os.environ.pop("LLM_API_KEY", None)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import config, main, pdfgen, speech  # noqa: E402
from app.dialogue import Call  # noqa: E402
from app.seed import sample_records  # noqa: E402


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(config, "HELPER_PIN", "")
    with TestClient(main.app) as c:
        if not c.get("/api/requests/KKR-9001").status_code == 200:
            c.post("/api/samples")
        yield c


def png() -> bytes:
    from PIL import Image

    buf = io.BytesIO()
    Image.new("RGB", (40, 30), "white").save(buf, "PNG")
    return buf.getvalue()


def test_security_headers(client):
    for path in ("/api/health", "/api/requests", "/"):
        h = client.get(path).headers
        assert h["x-content-type-options"] == "nosniff", path
        assert h["x-frame-options"] == "DENY", path
        assert h["referrer-policy"] == "same-origin", path
    assert client.get("/api/requests").headers["cache-control"] == "no-store"


def test_an_upload_can_only_come_back_as_audio(client):
    page = b"<html><script>alert(document.cookie)</script></html>"
    r = client.post("/api/requests/KKR-9001/audio", files={"file": ("x.html", page, "text/html")})
    assert r.status_code == 200
    url = r.json()["urls"]["audio"][-1]
    got = client.get(url)
    assert got.status_code == 200 and got.headers["content-type"] == "audio/webm"
    assert got.headers["x-content-type-options"] == "nosniff"


def test_files_outside_the_data_folder_are_never_served(client):
    main.store.update_request("KKR-9002", {"application_pdf": "/etc/passwd"})
    try:
        assert client.get("/api/requests/KKR-9002/files/application.pdf").status_code == 403
    finally:
        main.store.update_request("KKR-9002", main._make_application(main.store.get_request("KKR-9002")))


def test_tts_only_voices_the_agents_own_lines(client, monkeypatch):
    async def fake_tts(text, lang):
        return b"RIFF-fake-wav"

    monkeypatch.setattr(speech, "enabled", lambda: True)
    monkeypatch.setattr(speech, "synthesize", fake_tts)
    r = client.post("/api/calls", json={"lang": "hi"}).json()
    line = r["agent"][0]
    for text in {line["speak"], line["text"]}:
        ok = client.post("/api/tts", json={"text": text, "lang": line["lang"]})
        assert ok.status_code == 200 and ok.content == b"RIFF-fake-wav"
    other = client.post("/api/tts", json={"text": "कुछ भी बोलो, मुफ़्त में", "lang": "hi"})
    assert other.status_code == 403 and other.json()["error"] == "not_an_agent_line"
    assert client.post("/api/tts", json={"text": "x" * 2501, "lang": "hi"}).status_code == 422


def test_stt_refuses_a_huge_upload(client, monkeypatch):
    monkeypatch.setattr(speech, "enabled", lambda: True)
    big = b"\0" * (main.MAX_STT + 1)
    assert client.post("/api/stt", files={"file": ("a.wav", big, "audio/wav")}).status_code == 400


def test_settings_with_the_wrong_shape_are_refused(client):
    for bad in [{"union": "Mazdoor Kisan Shakti Sangathan"},
                {"default_state": "Goa"},
                {"caller_id": 9876543210},
                {"pause_windows": {"Bihar": [{"from": "12-15", "to": "01-05", "label": 5}]}},
                {"pause_windows": {"Bihar": {"from": "12-15", "to": "01-05"}}},
                {"pause_windows": {"Kerala": [{"from": "12-15", "to": "01-05", "label": "x"}]}},
                {"pause_windows": {"Bihar": [{"from": "02-30", "to": "03-05", "label": "x"}]}}]:
        assert client.put("/api/settings", json=bad).status_code == 400, bad
    ok = client.put("/api/settings", json={"pause_windows": {"Bihar": [{"from": "12-5", "to": "1-5", "label": "Rabi"}]},
                                           "unknown_key": "ignored"})
    assert ok.status_code == 200
    s = ok.json()
    assert s["pause_windows"]["Bihar"] == [{"from": "12-05", "to": "01-05", "label": "Rabi"}]
    assert "unknown_key" not in s
    client.post("/api/settings/reset")


def test_resetting_settings_does_not_bring_removed_samples_back(client):
    main.store.put_settings({"samples_seeded": True, "helpline": "1800 999 9999"})
    s = client.post("/api/settings/reset").json()
    assert s["helpline"] != "1800 999 9999"
    assert main.store.get_settings().get("samples_seeded")  # so a restart does not seed them again


def test_a_bug_in_one_turn_does_not_cut_the_call(client, monkeypatch):
    cid = client.post("/api/calls", json={"lang": "hi"}).json()["call_id"]
    calls = {"n": 0}
    real_turn = Call.turn

    def flaky(self, *a, **kw):
        calls["n"] += 1
        if calls["n"] == 1:
            raise RuntimeError("boom")
        return real_turn(self, *a, **kw)

    monkeypatch.setattr(Call, "turn", flaky)
    r = client.post(f"/api/calls/{cid}/turn", json={"transcript": "हाँ"})
    assert r.status_code == 200
    body = r.json()
    assert body["state"] == "CONSENT" and not body["ended"] and body["listen"]
    assert body["agent"][0]["key"] == "not_understood"
    r = client.post(f"/api/calls/{cid}/turn", json={"transcript": "हाँ"}).json()
    assert r["state"] == "REQUEST"


def test_a_call_the_server_forgot_is_a_clean_404(client):
    for path in ("turn", "language", "hangup"):
        r = client.post(f"/api/calls/no-such-call/{path}", json={"transcript": "हाँ", "lang": "hi"})
        assert r.status_code == 404, path


def test_a_photo_before_consent_is_not_stored(client):
    cid = client.post("/api/calls", json={"lang": "hi"}).json()["call_id"]
    r = client.post(f"/api/calls/{cid}/photo", files={"file": ("card.png", png(), "image/png")})
    assert r.status_code == 200 and r.json()["state"] == "CONSENT"
    assert not (main.store.media_dir / "calls" / cid).exists()


def test_a_busy_call_does_not_hold_up_another(client):
    a = client.post("/api/calls", json={"lang": "hi"}).json()["call_id"]
    b = client.post("/api/calls", json={"lang": "hi"}).json()["call_id"]
    out = {}
    with main._lock_for(a):  # call A is busy, e.g. waiting up to 8 s for the language model
        t = threading.Thread(target=lambda: out.update(r=client.post(f"/api/calls/{b}/turn", json={"transcript": "हाँ"})))
        t.start()
        t.join(10)
        assert not t.is_alive()
    assert out["r"].status_code == 200 and out["r"].json()["state"] == "REQUEST"


def test_pdfs_can_be_made_by_several_calls_at_once(tmp_path):
    recs = sample_records(main.now())
    jobs = [(rec, tmp_path / f"{rec['id']}-{i}") for i in range(3) for rec in recs]
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(lambda j: pdfgen.make_application(*j), jobs))
    for files in results:
        with open(files["application_pdf"], "rb") as f:
            assert f.read(4) == b"%PDF"
