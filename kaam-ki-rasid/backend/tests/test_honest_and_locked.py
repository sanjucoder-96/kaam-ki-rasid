"""v1.5.0 item 3: the app only promises what it does, and with no helper PIN it shows nothing to the internet.

- No line says an SMS is on its way (the prototype sends none: it notes one in the helper's outbox), and none says
  "we will remind you" or "we'll call again later" on its own: a check-in that ends unclear marks the receipt
  "call back" for the helper, and says a union volunteer will call.
- With no HELPER_PIN the dashboard and its API answer only this computer and its local network. A tunnel (the
  phone line's) adds forwarding headers, so its visitors get "set a PIN" and nothing else; the phone webhooks and
  the public receipt check keep working. With a PIN, signing in works from anywhere, as before.
"""
import os
import re
import tempfile

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="kkr-test-"))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import config, main  # noqa: E402
from app import prompts as P  # noqa: E402
from app.dialogue import Call  # noqa: E402
from test_dialogue import NOW, REQUEST, FakeStore  # noqa: E402

# (a dated "we'll call again on 14 Dec" stays: that check-in call is on the receipt in the dashboard, with its date)
PROMISES = re.compile(r"SMS|एसएमएस|remind|याद दिला|call again later|बाद में फिर कॉल|ମନେ ପକାଇ|ପରେ ପୁଣି କଲ୍ କରିବୁ|"
                      r"గుర్తు చేస్తాం|తర్వాత మళ్ళీ కాల్|ನೆನಪಿಸುತ್ತೇವೆ|ನಂತರ ಮತ್ತೆ ಕರೆ", re.I)


def test_no_line_promises_an_sms_or_a_reminder_in_any_language():
    for key, v in P.T.items():
        for lang in ("hi", "roman", "en", "od", "te", "kn"):
            assert not PROMISES.search(v[lang]), (key, lang, v[lang])


def test_web_silence_ends_without_promising_an_sms_but_notes_one_for_the_helper():
    st = FakeStore()
    c = Call(st.services(), caller_id="+91 90000 00001")
    c.start()
    c.turn(None, event="no_speech")
    r = c.turn(None, event="no_speech")
    assert r["ended"] and "SMS" not in r["agent"][-1]["en"]
    assert r["sms"] and st.sms  # in the outbox (the screen says: not sent)


def test_a_check_in_that_ends_unclear_asks_the_helper_to_call_back():
    st = FakeStore(now=NOW)
    c = Call(st.services(), caller_id="+91 90000 00001")
    c.start(); c.turn("हाँ"); c.turn(REQUEST); c.turn("रामपुर")
    r = c.turn("हाँ")
    if r["state"] == "PAUSE_OFFER":
        c.turn("हाँ")
    rid = c.request_id
    k = Call(st.services(), kind="checkin", request_id=rid, which="before")
    k.start()
    k.turn("", event="unclear")
    r = k.turn("", event="unclear")
    assert r["ended"] and st.reqs[rid]["callback_requested"]
    assert r["agent"][-1]["en"] == "I couldn't hear clearly. A union volunteer will call you on this number."
    assert not st.reqs[rid].get("checkins")  # nothing sealed


# ------------------------------------------------------------------ no PIN: nothing for the internet
TUNNEL = {"X-Forwarded-For": "203.0.113.7", "Cf-Connecting-Ip": "203.0.113.7", "X-Forwarded-Proto": "https"}


@pytest.fixture
def open_app(monkeypatch):
    monkeypatch.setattr(config, "HELPER_PIN", "")
    with TestClient(main.app) as c:
        if c.get("/api/requests/KKR-9001").status_code != 200:
            c.post("/api/samples")
        yield c


def test_no_pin_the_dashboard_still_works_here(open_app):
    assert open_app.get("/api/requests").status_code == 200
    cfg = open_app.get("/api/config").json()
    assert "settings" in cfg and not cfg.get("remote_locked")


@pytest.mark.parametrize("headers", [TUNNEL, {"X-Forwarded-For": "198.51.100.4"}, {"Cf-Connecting-Ip": "198.51.100.4"},
                                     {"Forwarded": "for=198.51.100.4;proto=https"}])
def test_no_pin_a_visitor_through_a_tunnel_sees_nothing(open_app, headers):
    for path in ("/api/requests", "/api/requests/KKR-9001", "/api/settings", "/api/sms", "/api/phone/live"):
        r = open_app.get(path, headers=headers)
        assert r.status_code == 403 and r.json()["detail"] == "helper_pin_needed", path
    r = open_app.post("/api/calls", json={"lang": "hi"}, headers=headers)
    assert r.status_code == 403
    cfg = open_app.get("/api/config", headers=headers).json()
    assert cfg["remote_locked"] and "settings" not in cfg and "phone" not in cfg
    # the public receipt check is still public
    assert open_app.get("/v/KKR-9001", headers=headers).status_code == 200
    assert open_app.get("/api/verify/KKR-9001", headers=headers).status_code != 403


def test_no_pin_an_internet_address_without_a_tunnel_sees_nothing(monkeypatch):
    monkeypatch.setattr(config, "HELPER_PIN", "")
    for host in ("8.8.8.8", "2001:4860:4860::8888"):
        with TestClient(main.app, client=(host, 50000)) as c:
            assert c.get("/api/requests").status_code == 403, host
    for host in ("127.0.0.1", "192.168.1.20", "10.0.0.5", "172.17.0.1", "::1"):
        with TestClient(main.app, client=(host, 50000)) as c:
            assert c.get("/api/requests").status_code == 200, host


def test_with_a_pin_signing_in_works_through_a_tunnel(monkeypatch):
    monkeypatch.setattr(config, "HELPER_PIN", "4321")
    with TestClient(main.app, base_url="https://kkr.example.org") as c:
        assert c.get("/api/requests", headers=TUNNEL).status_code == 401
        assert c.post("/api/login", json={"pin": "4321"}, headers=TUNNEL).status_code == 200
        assert c.get("/api/requests", headers=TUNNEL).status_code == 200


# ------------------------------------------------------------------ twilio_check.py --fix (a new tunnel address)
def test_the_check_tool_points_the_number_at_a_new_tunnel_only_when_asked():
    from urllib.parse import parse_qs

    from test_phone import _check_tool
    tool = _check_tool()
    voice, status = tool.fix_target("https://new-words-here.trycloudflare.com/anything", "hi")
    assert voice == "https://new-words-here.trycloudflare.com/phone/voice?lang=hi"
    assert status == "https://new-words-here.trycloudflare.com/phone/status"
    assert tool.fix_target("https://x.trycloudflare.com", "menu")[0] == "https://x.trycloudflare.com/phone/voice"
    for bad in ("http://x.trycloudflare.com", "https://localhost:8080", "https://192.168.1.4", "abc"):
        assert tool.fix_target(bad, "hi")[0] is None, bad

    sent = []

    def http(method, url, data=None, headers=None, timeout=20):
        sent.append((method, url, parse_qs((data or b"").decode())))
        body = {"voice_url": parse_qs(data.decode())["VoiceUrl"][0]} if data else {}
        return 200, {}, json.dumps(body).encode(), 0.1

    import json
    tool.http = http
    sid = "AC" + "2" * 32
    n = {"sid": "PN" + "3" * 32, "phone_number": "+15005550006"}
    assert tool.apply_fix(sid, "t" * 32, n, voice, status, yes=True)
    method, url, fields = sent[0]
    assert method == "POST" and url.endswith(f"/Accounts/{sid}/IncomingPhoneNumbers/{n['sid']}.json")
    assert fields["VoiceUrl"] == [voice] and fields["VoiceMethod"] == ["POST"] and fields["StatusCallback"] == [status]
    # a number run by a TwiML App: the App's Voice URL is the one Twilio uses, so that is what changes
    sent.clear()
    assert tool.apply_fix(sid, "t" * 32, {**n, "voice_application_sid": "AP" + "4" * 32}, voice, status, yes=True)
    assert sent[0][1].endswith(f"/Applications/{'AP' + '4' * 32}.json")
    # Twilio refuses: said plainly, with the way to do it by hand
    tool.problems.clear()
    tool.http = lambda *a, **k: (401, {}, b"{}", 0.1)
    assert not tool.apply_fix(sid, "t" * 32, n, voice, status, yes=True)
    assert tool.problems and "Set it by hand" in tool.problems[0]
