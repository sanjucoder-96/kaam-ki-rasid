"""v1.12.0: the paper copy (application PDF and preview) can be drawn after the call: PDF_MODE=lazy draws it on first
download, PDF_MODE=background queues it right after the receipt is sealed. Either way the receipt and its record-book
line are saved inside the call, the links are there at once, and a download never fails because a job was lost."""
import os
import tempfile
import time
from datetime import timedelta

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="kkr-test-"))
os.environ.pop("SARVAM_API_KEY", None)
os.environ.pop("LLM_API_KEY", None)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import config, main, metrics, rules, tasks  # noqa: E402

REQ = ("मैं रमेश हूँ, मेरा जॉब कार्ड नंबर BH 05 002 014 001 / 245 है। मुझे और मेरी पत्नी सुनीता को {d} से "
       "14 दिन काम चाहिए।")
HI_MONTHS = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]


def request_text() -> str:
    d = main.now().date() + timedelta(days=2)
    while rules.pause_window("Bihar", d, rules.DEFAULT_SETTINGS):
        d += timedelta(days=1)
    return REQ.format(d=f"{d.day} {HI_MONTHS[d.month - 1]}")


def receipt_turn(c) -> dict:
    cid = c.post("/api/calls", json={"lang": "hi"}).json()["call_id"]
    t = lambda text: c.post(f"/api/calls/{cid}/turn", json={"transcript": text}).json()
    t("हाँ"); t(request_text()); t("रामपुर")
    r = t("हाँ")
    if r["state"] == "PAUSE_OFFER":
        r = t("हाँ")
    assert r["state"] == "SHARE"
    return r["receipt"]


def test_lazy_mode_seals_now_and_draws_on_first_download(monkeypatch):
    monkeypatch.setattr(config, "PDF_MODE", "lazy")
    with TestClient(main.app) as c:
        rec = receipt_turn(c)
        stored = main.store.get_request(rec["id"])
        assert stored["seal"]["hash"] and stored["application_pending"] and not stored.get("application_pdf")
        assert rec["urls"]["application_pdf"] and rec["urls"]["application_png"]     # links are there at once
        assert "application_pending" not in rec and "application_origin" not in rec  # internal fields stay inside
        before = metrics.PDF_RENDER.count(kind="application")
        pdf = c.get(rec["urls"]["application_pdf"])
        assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF"
        png = c.get(rec["urls"]["application_png"])
        assert png.status_code == 200 and png.content[:4] == b"\x89PNG"
        assert metrics.PDF_RENDER.count(kind="application") == before + 1             # drawn once, then kept
        assert main.store.get_request(rec["id"])["application_pending"] is False


def test_background_mode_draws_after_the_call_without_a_download(monkeypatch):
    monkeypatch.setattr(config, "PDF_MODE", "background")
    monkeypatch.setattr(config, "BACKGROUND_JOBS", "thread")
    with TestClient(main.app) as c:
        rec = receipt_turn(c)
        for _ in range(200):
            if main.store.get_request(rec["id"]).get("application_pdf"):
                break
            time.sleep(0.05)
        stored = main.store.get_request(rec["id"])
        assert stored.get("application_pdf") and stored["application_pending"] is False
        assert c.get(rec["urls"]["application_pdf"]).content[:4] == b"%PDF"


def test_a_lost_background_job_never_loses_the_pdf(monkeypatch):
    monkeypatch.setattr(config, "PDF_MODE", "background")
    monkeypatch.setattr(tasks, "submit", lambda fn, *a: "lost")          # the queue swallowed the job
    with TestClient(main.app) as c:
        rec = receipt_turn(c)
        assert not main.store.get_request(rec["id"]).get("application_pdf")
        assert c.get(rec["urls"]["application_pdf"]).content[:4] == b"%PDF"   # drawn on download instead


def test_inline_mode_is_unchanged(monkeypatch):
    monkeypatch.setattr(config, "PDF_MODE", "inline")
    with TestClient(main.app) as c:
        rec = receipt_turn(c)
        stored = main.store.get_request(rec["id"])
        assert stored.get("application_pdf") and not stored.get("application_pending")


def test_rendering_twice_is_harmless():
    with TestClient(main.app):
        pass
    rec = main.store.list_requests()[0]
    first = main.render_application(rec["id"])
    second = main.render_application(rec["id"])
    assert first["application_pdf"] == second["application_pdf"]
    assert main.render_application("KKR-NOPE") is None
