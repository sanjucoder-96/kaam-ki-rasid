import os
import tempfile

os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="kkr-test-")
os.environ["SEED_SAMPLE_DATA"] = "true"
os.environ.pop("SARVAM_API_KEY", None)
os.environ.pop("LLM_API_KEY", None)

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app, now  # noqa: E402

REQ = ("मैं रमेश हूँ, मेरा जॉब कार्ड नंबर BH 05 002 014 001 / 245 है। मुझे और मेरी पत्नी सुनीता को {d} से "
       "14 दिन काम चाहिए।")
HI_MONTHS = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]


def test_full_call_over_http():
    from datetime import timedelta
    with TestClient(app) as c:
        cfg = c.get("/api/config").json()
        assert cfg["voice"] == "browser" and cfg["extractor"] == "rules"
        assert c.get("/").status_code == 200  # web app served
        samples = c.get("/api/requests").json()["requests"]
        # the three samples (other test files may have left receipts in the shared test data folder)
        assert {"green", "amber", "red"} <= {r["color"] for r in samples}

        r = c.post("/api/calls", json={"lang": "hi"}).json()
        cid = r["call_id"]
        t = lambda **kw: c.post(f"/api/calls/{cid}/turn", json=kw).json()
        r = t(transcript="हाँ")
        d = now().date() + timedelta(days=2)
        r = t(transcript=REQ.format(d=f"{d.day} {HI_MONTHS[d.month - 1]}"))
        assert r["focus"] == "village"
        r = t(transcript="रामपुर")
        assert r["state"] == "READBACK"
        r = t(transcript="हाँ")
        assert r["state"] in ("SHARE", "PAUSE_OFFER")
        if r["state"] == "PAUSE_OFFER":
            r = t(transcript="हाँ")
        rid = r["receipt"]["id"]
        assert rid.startswith("KKR-") and r["receipt"]["urls"]["application_pdf"]
        pdf = c.get(r["receipt"]["urls"]["application_pdf"])
        assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF"
        png = c.get(r["receipt"]["urls"]["application_png"])
        assert png.status_code == 200 and png.content[:4] == b"\x89PNG"
        up = c.post(f"/api/requests/{rid}/audio", files={"file": ("call.webm", b"\x1aE\xdf\xa3fake", "audio/webm")})
        assert up.status_code == 200 and len(up.json()["urls"]["audio"]) == 1
        r = t(transcript="हाँ")
        assert r["ended"] and r["request"]["shared_with_union"]

        # before the due date, "no work" just notes it: the law still gives time
        r = c.post("/api/calls", json={"kind": "checkin", "request_id": rid, "which": "due"}).json()
        r = c.post(f"/api/calls/{r['call_id']}/turn", json={"transcript": "नहीं"}).json()
        assert r["ended"] and r["request"]["color"] == "amber" and not r.get("allowance")

        # demo: the check-in acts as if today were the due date -> red, and ONE offer. Nothing is drafted yet.
        r = c.post("/api/calls", json={"kind": "checkin", "request_id": rid, "which": "due", "jump": True}).json()
        cid = r["call_id"]
        r = c.post(f"/api/calls/{cid}/turn", json={"transcript": "नहीं"}).json()
        assert r["request"]["color"] == "red" and r["state"] == "GRIEVANCE_OFFER" and not r.get("allowance")
        assert not r["request"]["urls"]["allowance_pdf"] and not r.get("letter")
        assert c.get(f"/api/requests/{rid}/files/allowance.pdf").status_code == 404
        # the worker says yes -> the allowance application and the complaint letter, both drafts
        r = c.post(f"/api/calls/{cid}/turn", json={"transcript": "हाँ"}).json()
        assert r["ended"] and r["allowance"]["url"] and r["letter"]["grievance"]
        assert c.get(r["allowance"]["url"]).content[:4] == b"%PDF"
        assert c.get(r["letter"]["grievance"]).content[:4] == b"%PDF"
        assert r["request"]["case"]["grievance"]["via"] == "union"
        assert [s["key"] for s in r["request"]["steps"]][:4] == ["asked", "due", "allowance", "grievance"]

        lst = c.get("/api/requests").json()
        assert any(v["village"] == "रामपुर" for v in lst["villages"])

        # settings validation
        bad = c.put("/api/settings", json={"pause_windows": {"Bihar": [{"from": "13-40", "to": "01-01"}]}})
        assert bad.status_code == 400
        assert c.delete(f"/api/requests/{rid}").status_code == 200
        assert c.post("/api/stt", files={"file": ("a.wav", b"x", "audio/wav")}).status_code == 503
