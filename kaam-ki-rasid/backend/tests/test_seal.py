"""Receipts anyone can check: the record book of fingerprints, the QR code and the public check page."""
import os
import sqlite3
import tempfile
import threading
from datetime import timedelta
from pathlib import Path

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="kkr-test-"))
os.environ.pop("SARVAM_API_KEY", None)
os.environ.pop("LLM_API_KEY", None)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import config, main, seal  # noqa: E402
from app.store import Store  # noqa: E402

REQ = ("मैं रमेश हूँ, मेरा जॉब कार्ड नंबर BH 05 002 014 001 / 245 है। मुझे और मेरी पत्नी सुनीता को {d} से "
       "14 दिन काम चाहिए।")
HI_MONTHS = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(config, "HELPER_PIN", "")
    monkeypatch.setattr(config, "DEMO_TOOLS", True)
    main._checks.clear()
    with TestClient(main.app) as c:
        yield c


def make_receipt(c, caller="+91 90000 12345") -> dict:
    """A whole request call over HTTP, up to the end of the call."""
    cid = c.post("/api/calls", json={"lang": "hi", "caller_id": caller}).json()["call_id"]
    t = lambda **kw: c.post(f"/api/calls/{cid}/turn", json=kw).json()  # noqa: E731
    t(transcript="हाँ")
    d = main.now().date() + timedelta(days=2)
    t(transcript=REQ.format(d=f"{d.day} {HI_MONTHS[d.month - 1]}"))
    t(transcript="रामपुर")
    r = t(transcript="हाँ")
    if r["state"] == "PAUSE_OFFER":
        r = t(transcript="हाँ")
    assert r["state"] == "SHARE", r["state"]
    rid = r["receipt"]["id"]
    r = t(transcript="नहीं")  # don't share; the call ends and the full transcript is saved
    assert r["ended"]
    return c.get(f"/api/requests/{rid}").json()


def check(c, r, **kw) -> dict:
    path = r["seal"]["path"]
    return c.get("/api/verify/" + path.split("/v/", 1)[1], **kw).json()


def what(res) -> dict:
    return {x["what"]: x["ok"] for x in res["checks"]}


# ------------------------------------------------------------------ the happy path
def test_a_receipt_from_a_call_is_sealed_and_checks_green(client):
    r = make_receipt(client)
    s = r["seal"]
    assert s and s["line"] >= 1 and s["details_ok"] is True
    assert len(s["code"]) == 19  # 'AB12 CD34 EF56 7890'
    res = check(client, r)
    assert res["result"] == "ok", res
    assert what(res) == {"details": True, "book": True}
    # the full transcript (with the lines after the receipt) was saved and the seal still holds
    rec = main.store.get_request(r["id"])
    assert len(rec["transcript"]) > rec["seal"]["transcript_lines"] > 0


def test_the_check_page_shows_no_personal_data_and_is_locked_down(client):
    r = make_receipt(client, caller="+91 90000 55501")
    page = client.get(r["seal"]["path"])
    assert page.status_code == 200
    html = page.text
    assert "Genuine receipt" in html and r["id"] in html
    for private in ("रमेश", "सुनीता", "रामपुर", "55501", "BH-05-002-014-001"):
        assert private not in html, private
    assert "…/245" in html  # only the end of the job card number, to match the paper copy
    h = page.headers
    csp = h["content-security-policy"]
    assert "default-src 'none'" in csp and "font-src 'self'" in csp and "script-src" not in csp
    assert '<html lang="hi"' in html
    assert h["cache-control"] == "no-store" and h["referrer-policy"] == "no-referrer"
    assert h["x-robots-tag"] == "noindex" and h["x-frame-options"] == "DENY"
    assert "<script" not in html


def test_the_printed_fingerprint_can_be_typed_in(client):
    r = make_receipt(client)
    typed = r["seal"]["code"].lower()  # 'ab12 cd34 ef56 7890', as someone might type it
    page = client.get("/v", params={"r": r["id"].lower(), "h": typed})
    assert "Genuine receipt" in page.text
    assert client.get("/v", params={"r": r["id"], "h": "ab12"}).text.count("<form") == 1  # too short: asks again


def test_wrong_short_or_missing_codes(client):
    r = make_receipt(client)
    rid = r["id"]
    assert client.get(f"/api/verify/{rid}", params={"h": "0" * 16}).json()["result"] == "no_match"
    assert client.get(f"/api/verify/{rid}", params={"h": "abc"}).json()["result"] == "ask"
    assert client.get(f"/api/verify/{rid}").json()["result"] == "ask"
    assert client.get("/api/verify/KKR-9999", params={"h": "1" * 32}).json()["result"] == "no_match"
    page = client.get(f"/v/{rid}")
    assert page.status_code == 200 and "<form" in page.text and "रमेश" not in page.text
    # odd input is never echoed back
    page = client.get("/v", params={"r": "<script>alert(1)</script>", "h": "<b>x</b>"})
    assert "<script>alert" not in page.text and "<b>x</b>" not in page.text


# ------------------------------------------------------------------ changes are caught
def test_tamper_demo_turns_red_and_undo_turns_green(client):
    r = make_receipt(client)
    t = client.post(f"/api/requests/{r['id']}/tamper").json()
    assert t["seal"]["details_ok"] is False and t["seal"]["demo_changed"] is True
    assert t["created_at"] != r["created_at"] and t["due_date_from_call"] != r["due_date_from_call"]
    res = check(client, r)
    assert res["result"] == "changed" and what(res)["details"] is False and what(res)["book"] is True
    assert "changed after this receipt was made" in client.get(r["seal"]["path"]).text
    u = client.post(f"/api/requests/{r['id']}/tamper").json()
    assert u["seal"]["details_ok"] is True and u["created_at"] == r["created_at"]
    assert check(client, r)["result"] == "ok"


def test_any_sealed_detail_or_word_counts(client):
    r = make_receipt(client)
    rid = r["id"]
    for change in ({"days": 20}, {"job_card": "BH-05-002-014-001/246"}, {"phone": "+91 90000 99999"},
                   {"names": [{"name": "रमेश", "rel": None}]}):
        old = {k: main.store.get_request(rid)[k] for k in change}
        main.store.update_request(rid, change)
        assert check(client, r)["result"] == "changed", change
        main.store.update_request(rid, old)
        assert check(client, r)["result"] == "ok", change
    rec = main.store.get_request(rid)
    words = [dict(x) for x in rec["transcript"]]
    words[1]["text"] = "कुछ और"  # rewrite what the caller said
    main.store.update_request(rid, {"transcript": words})
    assert check(client, r)["result"] == "changed"
    main.store.update_request(rid, {"transcript": rec["transcript"]})
    # status changes after the call are not "tampering"
    main.store.update_request(rid, {"status": "work_given", "shared_with_union": True})
    assert check(client, r)["result"] == "ok"


def test_recordings_photos_and_checkins_are_sealed(client, tmp_path):
    from PIL import Image
    import io

    r = make_receipt(client)
    rid = r["id"]
    up = client.post(f"/api/requests/{rid}/audio", files={"file": ("a.webm", b"\x1aE\xdf\xa3voice", "audio/webm")})
    assert up.status_code == 200
    buf = io.BytesIO()
    Image.new("RGB", (40, 30), "white").save(buf, "PNG")
    for _ in range(2):  # a second stamped photo replaces the first; the newest is checked
        assert client.post(f"/api/requests/{rid}/stamped", files={"file": ("s.png", buf.getvalue(), "image/png")}
                           ).status_code == 200
    cid = client.post("/api/calls", json={"kind": "checkin", "request_id": rid, "which": "before"}).json()["call_id"]
    client.post(f"/api/calls/{cid}/turn", json={"transcript": "नहीं"})
    res = check(client, r)
    assert res["result"] == "ok", res
    assert what(res) == {"details": True, "audio": True, "stamped": True, "checkin": True, "book": True}

    rec = main.store.get_request(rid)
    audio = Path(rec["audio"][0]["path"])
    original = audio.read_bytes()
    audio.write_bytes(original + b"edited")
    assert what(check(client, r))["audio"] is False
    audio.write_bytes(original)
    stamped = Path(rec["stamped_photo"])
    keep = stamped.read_bytes()
    stamped.write_bytes(b"another photo")
    assert what(check(client, r))["stamped"] is False
    stamped.write_bytes(keep)
    # a check-in answer slipped into the database without going through a call
    main.store.update_request(rid, {"checkins": rec["checkins"] + [{"t": rec["created_at"], "which": "due",
                                                                    "answer": "yes", "days": 14}]})
    res = check(client, r)
    assert res["result"] == "changed" and what(res)["checkin_extra"] is False
    main.store.update_request(rid, {"checkins": rec["checkins"]})
    # an answer changed from "no" to "yes"
    main.store.update_request(rid, {"checkins": [dict(rec["checkins"][0], answer="yes")]})
    assert what(check(client, r))["checkin"] is False
    main.store.update_request(rid, {"checkins": rec["checkins"]})
    assert check(client, r)["result"] == "ok"


def test_deleting_by_voice_leaves_a_line_without_personal_data(client):
    phone = "+91 90000 77123"
    r = make_receipt(client, caller=phone)
    later = make_receipt(client)
    assert main.store.delete_phone_data(phone) == 1  # what "mera data hatao" does
    res = check(client, r)
    assert res["result"] == "deleted" and res["deleted"]["by"] == "worker"
    page = client.get(r["seal"]["path"]).text
    assert "at the worker" in page and "by voice" in page and "रमेश" not in page
    lines = client.get("/api/book").json()["lines"]
    mine = [x for x in lines if x["receipt_id"] == r["id"]]
    assert [x["kind"] for x in mine] == ["request", "deleted"]
    dump = repr(mine)
    assert phone not in dump and "रमेश" not in dump and "BH" not in dump
    assert check(client, later)["result"] == "ok"  # the book is still whole


def test_deleting_from_the_dashboard_says_so(client):
    r = make_receipt(client)
    assert client.delete(f"/api/requests/{r['id']}").status_code == 200
    res = check(client, r)
    assert res["result"] == "deleted" and res["deleted"]["by"] == "helper"
    assert "helper dashboard" in client.get(r["seal"]["path"]).text


def test_a_receipt_removed_behind_the_apps_back_is_missing(client):
    r = make_receipt(client)
    with main.store.lock, main.store.db:
        main.store.db.execute("DELETE FROM requests WHERE id = ?", (r["id"],))
    assert check(client, r)["result"] == "missing"


def test_samples_are_not_sealed(client):
    client.post("/api/samples")
    r = client.get("/api/requests/KKR-9001").json()
    assert r["seal"] is None
    assert not [x for x in client.get("/api/book").json()["lines"] if x["receipt_id"].startswith("KKR-90")]


# ------------------------------------------------------------------ the record book itself
def _rec(i: int) -> dict:
    return {"id": f"KKR-{i:04d}", "created_at": f"2026-12-13T11:{i % 60:02d}:00+05:30", "phone": f"+91 90000 1{i:04d}",
            "lang": "hi", "status": "waiting", "names": [{"name": "रमेश", "rel": None}],
            "job_card": "BH-05-002-014-001/245", "job_card_photo": None, "village": "रामपुर", "state": "Bihar",
            "start_date": "2026-12-14", "days": 14, "due_date": "2026-12-28", "incomplete_reason": None,
            "transcript": [{"t": "2026-12-13T11:00:00+05:30", "who": "caller", "text": "काम चाहिए"}]}


@pytest.fixture
def book(tmp_path):
    s = Store(tmp_path)
    recs = [s.save_new_receipt(_rec(i)) for i in range(1, 6)]
    return s, recs


def _res(s: Store, rec: dict, code=None, line=None):
    code = rec["seal"]["hash"][:32] if code is None else code
    return seal.check_receipt(rec["id"], s.get_request(rec["id"]), s.chain_for(rec["id"]), seal.check_chain(s.chain_all()),
                              code, line or rec["seal"]["line"], s.media_dir)


def test_editing_an_old_line_breaks_every_later_check(book):
    s, recs = book
    assert all(_res(s, r)["result"] == "ok" for r in recs)
    with s.lock, s.db:
        s.db.execute("UPDATE chain SET digest = ? WHERE seq = 2", ("f" * 64,))
    chk = seal.check_chain(s.chain_all())
    assert chk == {"ok": False, "entries": 5, "broken_at": 2, "head": None}
    res = _res(s, recs[4])
    assert res["result"] == "changed" and what(res) == {"details": True, "book": False}


def test_rewriting_the_whole_book_is_caught_by_the_paper_copy(book):
    """Someone changes receipt 2 and recomputes every fingerprint so the book is consistent again."""
    s, recs = book
    s.update_request(recs[1]["id"], {"days": 30})
    rows = s.chain_all()
    prev = seal.GENESIS
    with s.lock, s.db:
        for e in rows:
            if e["receipt_id"] == recs[1]["id"]:
                e["digest"] = seal.request_digest(s.get_request(e["receipt_id"]))
            e["prev"] = prev
            e["hash"] = seal.entry_hash(e)
            prev = e["hash"]
            s.db.execute("UPDATE chain SET digest=?, prev=?, hash=? WHERE seq=?", (e["digest"], e["prev"], e["hash"],
                                                                                  e["seq"]))
    assert seal.check_chain(s.chain_all())["ok"]  # internally consistent again...
    assert _res(s, recs[1])["result"] == "no_match"  # ...but the worker's QR code no longer matches
    assert _res(s, recs[3])["result"] == "no_match"  # nor does anyone else's after it
    assert _res(s, recs[0])["result"] == "ok"  # receipts before the change are untouched


def test_cutting_lines_off_the_end_is_caught_by_the_line_number(book):
    s, recs = book
    with s.lock, s.db:
        s.db.execute("DELETE FROM chain WHERE seq >= 4")
    res = _res(s, recs[4])
    assert res["result"] == "lines_removed" and res["chain"]["entries"] == 3
    assert _res(s, recs[0])["result"] == "ok"


def test_sealing_from_many_calls_at_once_keeps_the_book_linked(tmp_path):
    s = Store(tmp_path)
    errors = []

    def worker(k):
        try:
            for j in range(10):
                rec = s.save_new_receipt(_rec(k * 100 + j))
                s.add_checkin(rec["id"], {"t": rec["created_at"], "which": "before", "answer": "no"})
        except Exception as e:  # noqa: BLE001
            errors.append(e)

    threads = [threading.Thread(target=worker, args=(k,)) for k in range(8)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert not errors
    chk = seal.check_chain(s.chain_all())
    assert chk["ok"] and chk["entries"] == 160
    assert sorted(e["seq"] for e in s.chain_all()) == list(range(1, 161))


def test_the_book_survives_a_restart(tmp_path):
    s = Store(tmp_path)
    rec = s.save_new_receipt(_rec(1))
    s.db.close()
    s2 = Store(tmp_path)
    assert _res(s2, rec)["result"] == "ok"
    if config.DATABASE_URL:  # v1.9.1: the same suite also runs on PostgreSQL (app/db.py)
        assert s2.db.execute("SELECT COUNT(*) FROM chain").fetchone()[0] == 1
    else:
        assert sqlite3.connect(str(tmp_path / "kaam-ki-rasid.db")).execute("SELECT COUNT(*) FROM chain").fetchone()[0] == 1


def test_a_deleted_receipts_fingerprint_cannot_be_traced_back(book):
    """Each receipt has a random salt: knowing every detail is not enough to recompute its fingerprint."""
    s, recs = book
    rec = recs[2]
    s.delete_phone_data(rec["phone"])
    guess = dict(rec, seal={"salt": None, "transcript_lines": 1})
    first = next(e for e in s.chain_for(rec["id"]) if e["kind"] == "request")
    assert seal.request_digest(guess) != first["digest"]
    assert len(rec["seal"]["salt"]) == 32


# ------------------------------------------------------------------ access, limits, settings, PDF
def test_check_is_public_but_the_rest_needs_the_pin(client, monkeypatch):
    r = make_receipt(client)
    monkeypatch.setattr(config, "HELPER_PIN", "4321")
    anon = TestClient(main.app)
    assert anon.get(r["seal"]["path"]).status_code == 200
    assert anon.get("/api/verify/" + r["seal"]["path"].split("/v/", 1)[1]).json()["result"] == "ok"
    for path in (r["seal"]["qr"], "/api/book", f"/api/requests/{r['id']}"):
        assert anon.get(path).status_code == 401, path
    assert anon.post(f"/api/requests/{r['id']}/tamper").status_code == 401


def test_checks_are_rate_limited(client, monkeypatch):
    r = make_receipt(client)
    monkeypatch.setattr(main, "CHECKS_PER_MINUTE", 3)
    main._checks.clear()
    codes = [client.get(r["seal"]["path"]).status_code for _ in range(4)]
    assert codes == [200, 200, 200, 429]
    assert check(client, r).get("detail")  # the JSON check counts too
    main._checks.clear()


def test_demo_tools_can_be_turned_off(client, monkeypatch):
    r = make_receipt(client)
    monkeypatch.setattr(config, "DEMO_TOOLS", False)
    assert client.post(f"/api/requests/{r['id']}/tamper").status_code == 403
    assert client.get("/api/config").json()["demo_tools"] is False


def test_public_address_setting(client):
    assert client.put("/api/settings", json={"public_url": "javascript:alert(1)"}).status_code == 400
    assert client.put("/api/settings", json={"public_url": "https://a b.org"}).status_code == 400
    s = client.put("/api/settings", json={"public_url": "https://kkr.example.org/"}).json()
    assert s["public_url"] == "https://kkr.example.org"
    try:
        r = make_receipt(client)
        info = main._verify_info(main.store.get_request(r["id"]))
        assert info["url"].startswith(f"https://kkr.example.org/v/{r['id']}?h=") and info["line"] == r["seal"]["line"]
        assert client.get("/api/config").json()["public_url"] == "https://kkr.example.org"
        svg = client.get(r["seal"]["qr"])
        assert svg.status_code == 200 and svg.headers["content-type"].startswith("image/svg+xml")
        assert svg.text.startswith("<svg") and "<script" not in svg.text
    finally:
        client.put("/api/settings", json={"public_url": ""})


def test_without_a_public_address_the_qr_uses_the_address_the_call_came_from(client):
    c = TestClient(main.app, base_url="https://abc-tunnel.example.net")
    r = make_receipt(c)
    rec = main.store.get_request(r["id"])
    import pypdfium2 as pdfium

    pdf = pdfium.PdfDocument(rec["application_pdf"])
    try:
        text = pdf[0].get_textpage().get_text_range()
    finally:
        pdf.close()
    assert "https://abc-tunnel.example.net/v" in text
    assert r["seal"]["code"] in text  # the fingerprint is printed under the QR code


class _Req:
    def __init__(self, host, proto=""):
        self.headers = {"host": host, "x-forwarded-proto": proto}
        self.url = type("U", (), {"scheme": "http"})()


def test_only_a_real_host_name_goes_into_a_qr_code():
    assert main._origin_of(_Req("kkr.example.org", "https")) == "https://kkr.example.org"
    assert main._origin_of(_Req("192.168.1.23:8080")) == "http://192.168.1.23:8080"
    assert main._origin_of(_Req("evil.com/phish?x=")) == ""
    assert main._origin_of(_Req("a.org", "javascript")) == "http://a.org"
