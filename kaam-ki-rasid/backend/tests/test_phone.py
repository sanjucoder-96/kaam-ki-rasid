"""The phone line: Twilio's webhooks, signed the way Twilio signs them, drive the same calls as the web app.

No Twilio account is needed: the REST calls (dial, recordings) are replaced by fakes, and Sarvam by stand-ins."""
import time
import hashlib
import secrets
import xml.etree.ElementTree as ET
from datetime import timedelta
from urllib.parse import urlencode, urljoin, urlsplit

import pytest
from fastapi.testclient import TestClient

from app import config, main, phone, rules, speech
from app.dialogue import Call
from test_seal import HI_MONTHS, REQ

TOKEN = "test-auth-token-0123456789abcdef"
SID = "AC" + "0" * 32
NUMBER = "+15005550006"
BASE = "https://kkr.example.org"  # the public address Twilio calls
WORKER = "+919876543210"
REC_URL = f"https://api.twilio.com/2010-04-01/Accounts/{SID}/Recordings/RE" + "a" * 32


def sid(n: int) -> str:
    return f"CA{n:032x}"


@pytest.fixture
def line(monkeypatch):
    monkeypatch.setattr(config, "HELPER_PIN", "")
    monkeypatch.setattr(config, "DEMO_TOOLS", True)
    monkeypatch.setattr(config, "TWILIO_AUTH_TOKEN", TOKEN)
    monkeypatch.setattr(config, "TWILIO_ACCOUNT_SID", SID)
    monkeypatch.setattr(config, "TWILIO_NUMBER", NUMBER)
    monkeypatch.setattr(config, "PHONE_RECORD", True)
    monkeypatch.setattr(config, "PHONE_TTS", "twilio")
    monkeypatch.setattr(speech, "enabled", lambda: False)  # no Sarvam (so no Odia), unless a test turns it on
    monkeypatch.setattr(config, "PHONE_LANGUAGES", ["hi"])  # a Hindi-only line, no menu, unless a test sets more
    monkeypatch.setattr(config, "PHONE_TRIAL", "false")  # a paid account (no step limit, Odia allowed) unless a test says
    rest: list = []  # what the app asked Twilio's REST API to do
    monkeypatch.setattr(phone, "start_recording", lambda call_sid, cb: rest.append(("record", call_sid, cb)))
    monkeypatch.setattr(phone, "delete_recording", lambda url: rest.append(("delete", url)))

    def dial(to, answer_url, status_url):
        rest.append(("dial", to, answer_url, status_url))
        return sid(9000 + len(rest))

    monkeypatch.setattr(phone, "dial", dial)
    monkeypatch.setattr(main, "_dials", [])
    # every test call comes from the same number: a fresh call each time, unless a test greets a returning caller
    main.store.put_settings({"public_url": BASE, "greet_returning": "off"})
    with TestClient(main.app) as c:
        c.rest = rest
        yield c
    main.store.put_settings({"public_url": "", "greet_returning": "phone"})


def signed(c, path: str, params: dict, base: str = BASE, token: str = TOKEN, **kw):
    """POST a webhook the way Twilio does: form-encoded, signed over the full URL it requested."""
    pairs = list(params.items())
    headers = {"Content-Type": "application/x-www-form-urlencoded",
               "X-Twilio-Signature": phone.signature(token, urljoin(base, path), pairs)}
    headers.update(kw.pop("headers", {}))
    return c.post(path, content=urlencode(pairs), headers=headers, **kw)


def twiml(r) -> ET.Element:
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/xml")
    root = ET.fromstring(r.text)
    assert root.tag == "Response"
    return root


def spoken(root) -> str:
    return " ".join((e.text or "") for e in root.iter("Say"))


def wait_for(pred, seconds=2.0):
    end = time.time() + seconds
    while time.time() < end:
        if pred():
            return True
        time.sleep(0.02)
    return pred()


class Phone:
    """One phone call as Twilio would drive it: ring, then answer each <Gather> / <Record> it was given."""

    def __init__(self, c, n=1, frm=WORKER):
        self.c, self.sid, self.frm = c, sid(n), frm
        self.root: ET.Element | None = None

    def base(self, **extra):
        return {"AccountSid": SID, "CallSid": self.sid, "From": self.frm, "To": NUMBER, "CallStatus": "in-progress",
                "Direction": "inbound", "CallerName": "", **extra}

    def ring(self):
        self.root = twiml(signed(self.c, "/phone/voice", self.base(CallStatus="ringing")))
        return self.root

    @property
    def call(self) -> Call:
        return main._calls[main._phone_sids[self.sid]]

    def action(self, tag="Gather"):
        el = self.root.find(tag)
        assert el is not None, f"no <{tag}> in {ET.tostring(self.root, encoding='unicode')[:400]}"
        return el.get("action")

    def post(self, path, **params):
        self.root = twiml(signed(self.c, path, self.base(**params)))
        return self.root

    def say(self, text, confidence="0.92"):
        return self.post(self.action(), SpeechResult=text, Confidence=confidence)

    def press(self, digits):
        return self.post(self.action(), Digits=digits)

    def silence(self):
        return self.post(self.action())

    @property
    def ended(self) -> bool:
        return self.root.find("Hangup") is not None


def start_date():
    """Two days from today, moved past any sample farm pause for Bihar (the job card in REQ is a Bihar card), so
    these tests pass on every day of the year. Before 1.8.0 they failed from 13 Dec to 3 Jan: today + 2 fell in the
    sample Rabi pause (15 Dec - 5 Jan), the call moved the start date past it and the date check failed."""
    d = main.now().date() + timedelta(days=2)
    while rules.pause_window("Bihar", d, rules.DEFAULT_SETTINGS):
        d += timedelta(days=1)
    return d, REQ.format(d=f"{d.day} {HI_MONTHS[d.month - 1]}")


def finish(p: Phone):
    """From the read-back to the end of a request call, by keypad: yes, (yes to the pause offer), no sharing."""
    assert p.call.state == "READBACK", p.call.state
    p.press("1")
    if p.call.state == "PAUSE_OFFER":
        p.press("1")
    assert p.call.state == "SHARE", p.call.state
    rid = p.call.request_id
    p.press("2")
    assert p.ended
    return rid


def phone_receipt(c, n=1, frm=WORKER) -> dict:
    p = Phone(c, n, frm)
    p.ring()
    p.say("हाँ")
    p.say(start_date()[1])
    p.say("रामपुर")
    return main.store.get_request(finish(p))


# ------------------------------------------------------------------ off, and only Twilio can drive a call
def test_off_without_twilio_settings(line, monkeypatch):
    monkeypatch.setattr(config, "TWILIO_AUTH_TOKEN", "")
    assert signed(line, "/phone/voice", {"CallSid": sid(1)}).status_code == 404
    assert line.get("/phone/audio/x.wav").status_code == 404
    assert line.get("/api/phone/live").json() == {"on": False, "calls": []}
    assert line.get("/api/config").json()["phone"]["on"] is False
    assert line.post("/api/phone/call", json={"phone": WORKER}).status_code == 503


def test_unsigned_or_forged_webhooks_are_refused(line):
    p = {"CallSid": sid(1), "From": WORKER, "To": NUMBER}
    assert line.post("/phone/voice", data=p).status_code == 403  # no signature
    assert signed(line, "/phone/voice", p, token="someone-elses-token").status_code == 403
    assert signed(line, "/phone/voice", p, base="https://evil.example.com").status_code == 403
    # signed, then a value changed on the way
    sig = phone.signature(TOKEN, BASE + "/phone/voice", list(p.items()))
    r = line.post("/phone/voice", content=urlencode({**p, "From": "+919999999999"}),
                  headers={"X-Twilio-Signature": sig, "Content-Type": "application/x-www-form-urlencoded"})
    assert r.status_code == 403
    assert not main._phone_sids.get(sid(1))


def test_the_signature_is_twilios():
    """Golden values from Twilio's own SDK (twilio-python 9.14 RequestValidator), including Twilio's documented
    example; the SDK is not needed to run the app."""
    doc = [("CallSid", "CA1234567890ABCDE"), ("Caller", "+12349013030"), ("Digits", "1234"),
           ("From", "+12349013030"), ("To", "+18005551212")]
    assert phone.signature("12345", "https://mycompany.com/myapp.php?foo=1&bar=2", doc) == "0/KCTR6DLpKmkAf8muzZqo1nDgQ="
    ours = [("CallSid", "CA" + "1" * 32), ("From", WORKER), ("To", NUMBER), ("CallerName", ""), ("Direction", "inbound")]
    assert phone.signature(TOKEN, BASE + "/phone/voice", ours) == "5CKnARqqOKY1gWhEF6MUOmHyGl0="
    turn = [("CallSid", "CA" + "2" * 32), ("Digits", "05*002*014*001*245"), ("SpeechResult", "हाँ जी, मेरा नाम रमेश है"),
            ("Confidence", "0.91")]
    assert phone.signature(TOKEN, BASE + "/phone/turn?c=abc123def456&rec=1", turn) == "keCQAYfDe2N9RTO8Ns0injA3AQ8="


def test_twilio_may_sign_with_the_default_port(line, monkeypatch):
    monkeypatch.setattr(config, "TWILIO_AUTH_TOKEN", TOKEN)
    ours = [("CallSid", "CA" + "1" * 32), ("From", WORKER), ("To", NUMBER), ("CallerName", ""), ("Direction", "inbound")]
    with_port = "exRMc4/vj5LQH+zIJYtJoGtfQFM="  # the SDK's signature for https://kkr.example.org:443/phone/voice
    assert phone.signature_ok([BASE + "/phone/voice"], ours, with_port)
    assert not phone.signature_ok([BASE + "/phone/voice"], ours, "")
    assert not phone.signature_ok([BASE + "/phone/other"], ours, with_port)


def test_the_host_the_tunnel_passes_on_is_enough(line):
    """No public address set: Twilio's URL is rebuilt from the Host and X-Forwarded-Proto headers."""
    main.store.put_settings({"public_url": ""})
    tunnel = "https://abc-def.trycloudflare.com"
    params = {"CallSid": sid(5), "From": WORKER, "To": NUMBER}
    r = signed(line, "/phone/voice", params, base=tunnel,
               headers={"Host": "abc-def.trycloudflare.com", "X-Forwarded-Proto": "https"})
    assert twiml(r).find("Gather") is not None


# ------------------------------------------------------------------ 1.4.1: Twilio's URL behind any tunnel or proxy
TUNNEL = "https://quiet-river-demo-tent.trycloudflare.com"
STALE = "https://old-yesterday-tunnel-name.trycloudflare.com"  # yesterday's quick tunnel, still in Settings


def twilio_fields(n: int) -> dict:
    """Every field Twilio posts for an incoming call from an Indian mobile to a US trial number (made-up values),
    empty ones included: they are signed too."""
    return {"AccountSid": SID, "ApiVersion": "2010-04-01", "CallSid": sid(n), "CallStatus": "ringing",
            "CallToken": '{"parentCallInfoToken":"eyJhbGciOiJFUzI1NiJ9.e30.c2ln","identityHeaderTokens":[]}',
            "Called": NUMBER, "CalledCity": "SAN FRANCISCO", "CalledCountry": "US", "CalledState": "CA",
            "CalledZip": "94105", "Caller": WORKER, "CallerCity": "", "CallerCountry": "IN", "CallerState": "",
            "CallerZip": "", "Direction": "inbound", "From": WORKER, "FromCity": "", "FromCountry": "IN",
            "FromState": "", "FromZip": "", "To": NUMBER, "ToCity": "SAN FRANCISCO", "ToCountry": "US",
            "ToState": "CA", "ToZip": "94105"}


def twilio_post(c, voice_url: str, params: dict, headers: dict, token: str = TOKEN):
    """POST what Twilio sends for `voice_url` (the URL saved for the number), as it reaches the app after a proxy."""
    u = urlsplit(voice_url)
    h = {"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
         "X-Twilio-Signature": phone.signature(token, voice_url, list(params.items())), **headers}
    return c.post(u.path + (f"?{u.query}" if u.query else ""), content=urlencode(params), headers=h)


CLOUDFLARE = {"Host": TUNNEL[8:], "X-Forwarded-Proto": "https", "CF-Visitor": '{"scheme":"https"}'}


@pytest.mark.parametrize("voice_url,headers,settings,env", [
    # V4 got these right already
    (TUNNEL + "/phone/voice?lang=hi", CLOUDFLARE, "", ""),
    (TUNNEL + "/phone/voice?lang=hi", CLOUDFLARE, STALE, TUNNEL),
    (TUNNEL + ":443/phone/voice?lang=hi", CLOUDFLARE, "", ""),
    # V4 answered 403 to these
    (TUNNEL + "/phone/voice?lang=hi", {"Host": TUNNEL[8:]}, STALE, TUNNEL),  # no X-Forwarded-Proto reached the app
    (TUNNEL + "/phone/voice?lang=hi", {**CLOUDFLARE, "Host": "localhost:8080"}, STALE, TUNNEL),  # Host rewritten
    (TUNNEL + "/phone/voice?lang=hi", {**CLOUDFLARE, "Host": "localhost:8080", "X-Forwarded-Host": TUNNEL[8:]}, "", ""),
    ("http://" + TUNNEL[8:] + "/phone/voice?lang=hi", CLOUDFLARE, "", ""),  # saved as http://, arrived as https
])
def test_twilio_reaches_the_app_through_any_tunnel_or_proxy(line, monkeypatch, voice_url, headers, settings, env):
    monkeypatch.setattr(config, "PHONE_LANGUAGES", ["hi", "te", "kn"])
    monkeypatch.setattr(config, "PUBLIC_URL", env)
    main.store.put_settings({"public_url": settings})
    fields = twilio_fields(70)
    root = twiml(twilio_post(line, voice_url, fields, headers))
    assert root.find("Gather").get("language") == "hi-IN"  # ?lang=hi: straight to the consent question
    action = root.find("Gather").attrib["action"]
    target, origin = urlsplit(action), urlsplit(voice_url)
    assert (target.scheme, target.hostname, target.path) == (origin.scheme, origin.hostname, "/phone/turn")
    next_prompt = twiml(twilio_post(line, action, {**fields, "Digits": "1"}, headers))
    assert "जॉब कार्ड" in spoken(next_prompt)


def test_a_voice_url_saved_with_a_slash_at_the_end(line):
    """V4: 405 from the web app's static files, so Twilio said 'an application error has occurred'."""
    main.store.put_settings({"public_url": ""})
    p = twilio_fields(71)
    root = twiml(twilio_post(line, TUNNEL + "/phone/voice/?lang=hi", p, CLOUDFLARE))
    assert root.find("Gather").get("action").startswith(TUNNEL + "/phone/turn?c=")
    done = {"AccountSid": SID, "CallSid": p["CallSid"], "CallStatus": "completed"}
    assert twilio_post(line, TUNNEL + "/phone/status/", done, CLOUDFLARE).status_code == 204


def test_trial_console_without_signature_can_only_drive_its_own_gathers(line, monkeypatch, caplog):
    key = secrets.token_urlsafe(32)
    monkeypatch.setattr(config, "PHONE_TRIAL", "true")
    monkeypatch.setattr(config, "PUBLIC_URL", TUNNEL)
    monkeypatch.setattr(config, "PHONE_TRIAL_KEY_SHA256", hashlib.sha256(key.encode()).hexdigest())
    monkeypatch.setattr(config, "PHONE_RECORD", False)
    monkeypatch.setattr(config, "PHONE_LANGUAGES", ["hi", "te"])
    p = Phone(line, 78)
    entry = "/phone/voice?trial_key=" + key
    fields = p.base(CallStatus="ringing")
    assert line.post("/phone/voice", data=fields).status_code == 403
    assert line.post(entry, data={**fields, "AccountSid": "another"}).status_code == 403
    assert line.post(entry, data=fields, headers={"X-Twilio-Signature": "invalid"}).status_code == 403
    menu = twiml(line.post(entry, data=fields)).find("Gather").attrib["action"]
    assert menu.startswith(TUNNEL + "/phone/lang?") and key not in menu
    consent = twiml(line.post(menu, data=p.base(Digits="1"))).find("Gather").attrib["action"]
    assert consent.startswith(TUNNEL + "/phone/turn?") and key not in consent
    assert line.post(menu.replace("/lang?", "/turn?"), data=p.base(Digits="1")).status_code == 403
    assert line.post(consent, data=p.base(Digits="1", CallSid=sid(79))).status_code == 403
    assert line.post(consent + "&rec=1", data=p.base(Digits="1")).status_code == 403
    assert line.post(consent.replace("/turn?", "/recording?"), data=p.base()).status_code == 403
    assert "जॉब कार्ड" in spoken(twiml(line.post(consent, data=p.base(Digits="1"))))
    main._phone_meta[p.call.id]["started"] -= 601
    assert line.post(consent, data=p.base(Digits="1")).status_code == 403
    monkeypatch.setattr(config, "PHONE_TRIAL", "false")
    assert line.post(entry, data=fields).status_code == 403
    assert key not in caplog.text and consent.split("ticket=")[1] not in caplog.text


def test_sarvam_voice_files_are_on_the_address_twilio_called(line, monkeypatch):
    """V4 built <Play> URLs from the public address in Settings: yesterday's tunnel, which Twilio can't reach."""
    async def synthesize(text, lang, timeout=None):
        return b"RIFF-audio"

    monkeypatch.setattr(speech, "enabled", lambda: True)
    monkeypatch.setattr(speech, "synthesize", synthesize)
    monkeypatch.setattr(config, "PHONE_TTS", "sarvam")
    main.store.put_settings({"public_url": STALE})
    root = twiml(twilio_post(line, TUNNEL + "/phone/voice?lang=hi", twilio_fields(72), CLOUDFLARE))
    plays = [e.text for e in root.iter("Play")]
    assert plays and all(u.startswith(TUNNEL + "/phone/audio/") for u in plays)
    assert line.get(plays[0][len(TUNNEL):]).content == b"RIFF-audio"


def test_a_refused_webhook_says_what_was_checked_and_nothing_secret(line, caplog):
    main.store.put_settings({"public_url": ""})
    p = twilio_fields(73)
    secondary = "fedcba9876543210fedcba9876543210"  # a secondary token: Twilio never signs with it
    with caplog.at_level("WARNING", logger="kkr"):
        r = twilio_post(line, TUNNEL + "/phone/voice?lang=hi", p, CLOUDFLARE, token=secondary)
    assert r.status_code == 403
    text = caplog.text
    assert "signature header present: yes" in text and "shared-key header present: no" in text
    assert TUNNEL + "/phone/voice?lang=hi" in text and "http://" + TUNNEL[8:] + "/phone/voice?lang=hi" in text
    assert "form fields (26): AccountSid, ApiVersion, CallSid" in text and "PRIMARY Auth Token" in text
    sig = phone.signature(secondary, TUNNEL + "/phone/voice?lang=hi", list(p.items()))
    for secret in (TOKEN, secondary, sig, WORKER, WORKER[3:], NUMBER, p["CallSid"], "SAN FRANCISCO", "94105"):
        assert secret not in text
    caplog.clear()
    with caplog.at_level("WARNING", logger="kkr"):
        assert line.post("/phone/voice", data={"CallSid": sid(74)}).status_code == 403
    assert "signature header present: NO" in caplog.text and "cannot be authenticated by signature" in caplog.text


def test_a_junk_signature_header_is_a_403_not_a_crash(line):
    r = line.post("/phone/voice", content=b"CallSid=CA1",
                  headers={"Content-Type": "application/x-www-form-urlencoded", "X-Twilio-Signature": b"\xe9t\xe9"})
    assert r.status_code == 403


def test_the_tokens_shape_is_checked_without_saying_it():
    assert phone.token_problem("0123456789abcdef0123456789ABCDEF") is None
    assert phone.token_problem("") is None  # the line is off
    for bad in ("any-test-token", "Xy7" * 10 + "Q1", '"0123456789abcdef0123456789abcdef"',
                "0123456789abcdef 0123456789abcdef"):
        why = phone.token_problem(bad)
        assert why and bad not in why


def _check_tool():
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("twilio_check", Path(__file__).parents[1] / "tools" / "twilio_check.py")
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    tool.problems.clear()
    return tool


def test_the_check_tool_signs_like_twilio():
    tool = _check_tool()
    doc = [("CallSid", "CA1234567890ABCDE"), ("Caller", "+12349013030"), ("Digits", "1234"),
           ("From", "+12349013030"), ("To", "+18005551212")]
    assert tool.signature("12345", "https://mycompany.com/myapp.php?foo=1&bar=2", doc) == "0/KCTR6DLpKmkAf8muzZqo1nDgQ="
    f = list(twilio_fields(75).items())
    assert tool.signature(TOKEN, TUNNEL + "/phone/voice?lang=hi", f) == phone.signature(TOKEN, TUNNEL + "/phone/voice?lang=hi", f)


def test_the_check_tool_flags_voice_urls_the_app_cant_answer():
    tool = _check_tool()
    assert tool.check_voice_url(TUNNEL + "/phone/voice?lang=hi", "POST") and not tool.problems
    for url, method in ((TUNNEL + "/phone/voice", "GET"), (TUNNEL + "/voice", "POST"), ("", "POST"),
                        ("https://handler.twilio.com/twiml/EH123", "POST"), ("http://localhost:8080/phone/voice", "POST")):
        tool.problems.clear()
        assert not tool.check_voice_url(url, method) and tool.problems, url


def test_the_check_tool_against_the_app(line, monkeypatch):
    """The tool's signed rehearsal, routed into the app as Cloudflare would deliver it: passes with the right token,
    and says so plainly with a wrong one."""
    from urllib.parse import urlsplit
    tool = _check_tool()
    main.store.put_settings({"public_url": STALE})

    def http(method, url, data=None, headers=None, timeout=20):
        u = urlsplit(url)
        r = line.request(method, u.path + (f"?{u.query}" if u.query else ""), content=data,
                         headers={**(headers or {}), "Host": u.netloc, "X-Forwarded-Proto": u.scheme})
        return r.status_code, dict(r.headers), r.content, 0.2

    monkeypatch.setattr(tool, "http", http)
    tool.rehearse(TUNNEL + "/phone/voice?lang=hi", TOKEN, NUMBER, None, token_is_console=True)
    assert not tool.problems
    tool.rehearse(TUNNEL + "/phone/voice?lang=hi", "fedcba9876543210fedcba9876543210", NUMBER, None, True)
    assert len(tool.problems) == 1 and "403 bad signature" in tool.problems[0]


def test_a_huge_webhook_body_is_refused(line):
    r = line.post("/phone/voice", content=b"a=" + b"x" * 70000,
                  headers={"Content-Type": "application/x-www-form-urlencoded", "X-Twilio-Signature": "x"})
    assert r.status_code == 413


# ------------------------------------------------------------------ calling in, in Hindi
def test_a_hindi_call_by_voice_makes_a_sealed_receipt(line):
    p = Phone(line, 11)
    root = p.ring()
    g = root.find("Gather")
    assert g.get("input") == "dtmf speech" and g.get("language") == "hi-IN" and g.get("numDigits") == "1"
    # (v1.12.0: &s= is the step the answer belongs to, so a webhook sent twice is answered once)
    assert g.get("actionOnEmptyResult") == "true" and g.get("action") == f"{BASE}/phone/turn?c={p.call.id}&s=0"
    assert g.find("Say").get("voice") == config.PHONE_VOICE
    assert "रिकॉर्ड" in spoken(root) and "एक" in spoken(root)  # the consent question, then "press 1 for yes"
    assert not line.rest  # nothing is recorded before the caller says yes

    p.say("हाँ")
    assert wait_for(lambda: line.rest)
    assert line.rest[0] == ("record", p.sid, f"{BASE}/phone/recording?c={p.call.id}")
    g = p.root.find("Gather")
    assert g.get("numDigits") is None and g.get("speechTimeout") == "2"  # an open question: no 1-key limit

    d, req = start_date()
    p.say(req)
    assert p.call.state == "ASK" and p.call.pending == "village"
    p.say("रामपुर")
    said = spoken(p.root)  # the read-back, in the spoken form: the job card digit by digit
    assert said.startswith("मैंने सुना: रमेश और सुनीता, गाँव रामपुर") and "जॉब कार्ड: बी, एच। शून्य, पाँच।" in said
    assert "स्लैश, दो, चार, पाँच" in said and said.endswith("हाँ के लिए एक, ना के लिए दो दबाएँ।")
    rid = finish(p)
    rec = main.store.get_request(rid)
    assert rec["channel"] == "phone" and rec["phone"] == "+91 98765 43210"
    assert rec["job_card"] == "BH-05-002-014-001/245" and rec["village"] == "रामपुर"
    assert rec["start_date"] == d.isoformat() and rec["days"] == 14
    assert rec["seal"] and rec["transcript"]
    assert len(line.rest) == 1  # recording started once, not again on later yeses
    assert line.get(f"/api/requests/{rid}").json()["channel"] == "phone"


def test_a_call_by_keypad_only_where_numbers_are_asked(line):
    p = Phone(line, 12, frm="09876 543211")  # a caller ID with the trunk 0
    p.ring()
    p.press("1")  # consent
    assert p.call.state == "REQUEST"
    p.say("मेरा नाम रमेश है")
    d = start_date()[0]  # past any sample pause (see start_date)
    seen = set()
    while p.call.state == "ASK":
        pending = p.call.pending
        seen.add(pending)
        hint = phone.HINTS.get(pending, {}).get("hi")
        if hint:
            assert hint in spoken(p.root)  # "or press the digits ..."
        if pending == "job_card":
            p.press("05*002*014*001*245")  # '#' ends the input and is not sent
        elif pending == "start_date":
            p.press(f"{d.day:02d}{d.month:02d}")
        elif pending == "days":
            p.press("14")
        elif pending == "village":
            p.say("रामपुर")
        else:
            raise AssertionError(pending)
    assert {"job_card", "start_date", "days"} <= seen
    rec = main.store.get_request(finish(p))
    assert rec["phone"] == "+91 98765 43211"
    assert rec["job_card"] == "BH-05-002-014-001/245" and rec["start_date"] == d.isoformat() and rec["days"] == 14


def test_keypad_meanings():
    k = phone.keypad_text
    assert k("CONSENT", None, "1", None) == "haan" and k("READBACK", None, "2", None) == "nahi"
    assert k("CONSENT", None, "3", None) is None
    assert k("ASK", "days", "14", None) == "14 din" and k("CHECKIN_DAYS", None, "9#", None) == "9 din"
    assert k("ASK", "start_date", "1412", None) == "14/12" and k("ASK", "start_date", "512", None) == "5/12"
    assert k("ASK", "start_date", "7", None) == "7 tareekh" and k("ASK", "start_date", "12345", None) is None
    assert k("ASK", "job_card", "05*002*014*001*245", "Bihar") == "BH 05 002 014 001 / 245"
    assert k("ASK", "job_card", "12*004*019*003*56#", "Jharkhand") == "JH 12 004 019 003 / 56"
    assert k("ASK", "job_card", "05002014", "Bihar") is None  # no stars: the groups can't be told apart
    assert k("ASK", "names", "123", None) is None and k("REQUEST", None, "1", None) is None
    assert k("ASK", "days", "", None) is None and k("ASK", "days", "hangup", None) is None


def test_numbers():
    assert phone.e164("+91 98765 43210") == phone.e164("098765-43210") == phone.e164("9876543210") == WORKER
    for bad in ("+1 500 555 0006", "+91 22 2345 6789", "12345", "", "unknown-ab12cd"):
        assert phone.e164(bad) is None, bad
    assert phone.pretty(WORKER) == "+91 98765 43210"


def test_silence_twice_ends_the_call_without_promising_an_sms(line):
    before = len(main.store.list_sms())
    p = Phone(line, 13)
    p.ring()
    p.silence()
    assert not p.ended and "रिकॉर्ड" in spoken(p.root)  # the question again
    p.silence()
    assert p.ended and "SMS" not in spoken(p.root) and "एसएमएस" not in spoken(p.root)
    assert len(main.store.list_sms()) == before
    assert not line.rest


def test_unclear_consent_twice_ends_without_an_sms(line):
    before = len(main.store.list_sms())
    p = Phone(line, 14)
    p.ring()
    p.press("7")
    p.press("8")
    assert p.ended and "एसएमएस" not in spoken(p.root)
    assert len(main.store.list_sms()) == before


def test_no_photo_is_ever_offered_on_a_phone_call(line):
    p = Phone(line, 15)
    p.ring()
    p.say("हाँ")
    p.say("मेरा नाम रमेश है, गाँव रामपुर")
    while p.call.state == "ASK" and p.call.pending != "job_card":
        p.say({"start_date": "परसों", "days": "चौदह दिन"}.get(p.call.pending, "रामपुर"))
    assert p.call.pending == "job_card"
    p.press("12")  # not a job card
    p.press("34")
    assert p.call.state != "JOBCARD_PHOTO" and "फ़ोटो" not in spoken(p.root)


def test_low_confidence_speech_is_asked_again(line):
    p = Phone(line, 16)
    p.ring()
    p.say("हाँ", confidence="0.2")
    assert p.call.state == "CONSENT" and not p.ended


def test_what_the_caller_says_cannot_inject_twiml(line):
    p = Phone(line, 17)
    p.ring()
    p.say("हाँ")
    p.say('मेरा नाम <Hangup/> & "रमेश" है')
    root = p.root
    assert root.find("Hangup") is None and root.find("Gather") is not None


def test_one_calls_webhooks_cannot_drive_another(line):
    a, b = Phone(line, 21), Phone(line, 22, frm="+919876500022")
    a.ring()
    b.ring()
    # b's CallSid, signed, but aimed at a's call
    root = twiml(signed(line, f"/phone/turn?c={a.call.id}", b.base(Digits="1")))
    assert root.find("Hangup") is not None
    assert a.call.state == "CONSENT" and b.call.state == "CONSENT"


def test_hangup_mid_call_saves_nothing_and_the_live_panel_shows_no_words(line):
    p = Phone(line, 23)
    p.ring()
    p.say("हाँ")
    p.say("मेरा नाम रमेश है")
    live = line.get("/api/phone/live").json()["calls"]
    me = next(x for x in live if x["id"] == p.call.id)
    assert not me["ended"] and me["fields"]["names"][0]["name"] == "रमेश" and me["transcript"]
    r = signed(line, "/phone/status", p.base(CallStatus="completed", CallDuration="40"))
    assert r.status_code == 204 and p.call.ended
    me = next(x for x in line.get("/api/phone/live").json()["calls"] if x["id"] == p.call.id)
    assert me["ended"] and not me["saved"] and me["transcript"] == [] and me["fields"] is None


def test_the_live_panel_needs_the_helper_pin(line, monkeypatch):
    monkeypatch.setattr(config, "HELPER_PIN", "2468")
    with TestClient(main.app) as c:
        assert c.get("/api/phone/live").status_code == 401
        assert c.post("/api/phone/call", json={"phone": WORKER}).status_code == 401
        # Twilio's webhooks don't sign in: their signature is the check
        assert twiml(signed(c, "/phone/voice", {"CallSid": sid(24), "From": WORKER})).find("Gather") is not None


# ------------------------------------------------------------------ the recording
def test_the_recording_is_kept_with_the_receipt_and_deleted_from_twilio(line, monkeypatch):
    fetched = []
    monkeypatch.setattr(phone, "fetch_recording", lambda url, ext="wav", *a: fetched.append((url, ext)) or b"ID3-fake-mp3")
    rec = phone_receipt(line, 31)
    call_id = main._phone_sids[sid(31)]
    params = {"AccountSid": SID, "CallSid": sid(31), "RecordingSid": "RE" + "a" * 32, "RecordingUrl": REC_URL,
              "RecordingStatus": "completed", "RecordingDuration": "75", "RecordingChannels": "1"}
    assert signed(line, f"/phone/recording?c={call_id}", params).status_code == 204
    assert fetched == [(REC_URL, "mp3")]
    after = main.store.get_request(rec["id"])
    assert after["audio"][0]["type"] == "audio/mpeg" and after["audio"][0]["sha256"]
    assert any(e["kind"] == "file" for e in main.store.chain_for(rec["id"]))  # fingerprinted in the record book
    assert wait_for(lambda: ("delete", REC_URL) in line.rest)
    got = line.get(line.get(f"/api/requests/{rec['id']}").json()["urls"]["audio"][0])
    assert got.status_code == 200 and got.headers["content-type"].startswith("audio/mpeg")


def test_a_call_without_a_receipt_keeps_no_recording(line, monkeypatch):
    fetched = []
    monkeypatch.setattr(phone, "fetch_recording", lambda *a, **k: fetched.append(a) or b"x")
    p = Phone(line, 32)
    p.ring()
    p.say("हाँ")
    signed(line, "/phone/status", p.base(CallStatus="completed"))
    params = {"CallSid": p.sid, "RecordingUrl": REC_URL, "RecordingStatus": "completed"}
    assert signed(line, f"/phone/recording?c={p.call.id}", params).status_code == 204
    assert not fetched and wait_for(lambda: ("delete", REC_URL) in line.rest)


def test_only_twilio_recording_addresses_are_ever_fetched(line, monkeypatch):
    fetched = []
    monkeypatch.setattr(phone, "fetch_recording", lambda *a, **k: fetched.append(a) or b"x")
    rec = phone_receipt(line, 33)
    call_id = main._phone_sids[sid(33)]
    for url in ("https://evil.example.com/Recordings/RE1", REC_URL + "/../../x", "http://api.twilio.com/2010-04-01"):
        params = {"CallSid": sid(33), "RecordingUrl": url, "RecordingStatus": "completed"}
        assert signed(line, f"/phone/recording?c={call_id}", params).status_code == 204
    assert not fetched and not main.store.get_request(rec["id"]).get("audio")
    assert not phone.twilio_url("https://api.twilio.com.evil.com/2010-04-01/Accounts/AC" + "0" * 32 + "/Recordings/RE" + "a" * 32)


# ------------------------------------------------------------------ the app calls out
def test_calling_a_worker_back(line):
    r = line.post("/api/phone/call", json={"phone": "98765 43210", "lang": "hi"})
    assert r.status_code == 200, r.text
    out = r.json()
    kind, to, answer, status = line.rest[-1]
    assert (kind, to) == ("dial", WORKER) and out["to"] == "+91 98765 43210"
    assert answer == f"{BASE}/phone/out?c={out['call_id']}" and status == f"{BASE}/phone/status"
    live = line.get("/api/phone/live").json()["calls"][0]
    assert live["direction"] == "out" and not live["answered"] and not live["ended"]
    # picked up: the same consent question as calling in
    p = Phone(line)
    p.sid, p.frm = out["sid"], NUMBER
    p.root = twiml(signed(line, f"/phone/out?c={out['call_id']}", p.base(Direction="outbound-api", To=WORKER)))
    assert "रिकॉर्ड" in spoken(p.root) and p.call.channel == "phone" and p.call.caller_id == "+91 98765 43210"
    assert line.get("/api/phone/live").json()["calls"][0]["answered"]
    p.press("2")  # no consent: nothing is kept
    assert p.ended and not p.call.request_id


def test_calling_out_is_checked_and_limited(line, monkeypatch):
    assert line.post("/api/phone/call", json={"phone": "+1 500 555 0006"}).status_code == 400
    assert line.post("/api/phone/call", json={"phone": "+91 22 2345 6789"}).status_code == 400  # a landline
    assert line.post("/api/phone/call", json={"phone": WORKER, "lang": "od"}).status_code == 400  # no Sarvam
    assert line.post("/api/phone/call", json={"phone": WORKER}).status_code == 200
    assert line.post("/api/phone/call", json={"phone": WORKER}).status_code == 429  # a double click
    main.store.put_settings({"public_url": ""})
    assert line.post("/api/phone/call", json={"phone": "+919876500001"}).status_code == 400  # Twilio can't reach http
    main.store.put_settings({"public_url": BASE})
    monkeypatch.setattr(main, "DIALS_PER_HOUR", 2)
    assert line.post("/api/phone/call", json={"phone": "+919876500002"}).status_code == 200
    assert line.post("/api/phone/call", json={"phone": "+919876500003"}).status_code == 429
    monkeypatch.setattr(config, "TWILIO_ACCOUNT_SID", "")
    assert line.post("/api/phone/call", json={"phone": "+919876500004"}).status_code == 503


def test_a_failed_dial_says_why(line, monkeypatch):
    def refuse(*a):
        raise RuntimeError("Twilio 400: The number is unverified. Trial accounts may only make calls to verified numbers.")
    monkeypatch.setattr(phone, "dial", refuse)
    r = line.post("/api/phone/call", json={"phone": WORKER})
    assert r.status_code == 502 and "unverified" in r.json()["detail"]


def test_a_real_check_in_call_on_the_due_date(line):
    rec = phone_receipt(line, 41)
    web = main.store.get_request(rec["id"]) | {}
    # only receipts made on the phone line carry the worker's own number
    other = phone_receipt(line, 42, frm="+919876500042")
    main.store.update_request(other["id"], {"channel": "web"})
    assert line.post(f"/api/requests/{other['id']}/phone-call", json={"which": "due"}).status_code == 400

    r = line.post(f"/api/requests/{rec['id']}/phone-call", json={"which": "due", "jump": True})
    assert r.status_code == 200, r.text
    out = r.json()
    assert out["which"] == "due" and out["demo_date"] == web["due_date"]
    p = Phone(line)
    p.sid = out["sid"]
    p.root = twiml(signed(line, f"/phone/out?c={out['call_id']}", p.base(Direction="outbound-api")))
    assert "रसीद नंबर के के आर" in spoken(p.root) and "काम मिला?" in spoken(p.root) and p.call.state == "CHECKIN_ASK"
    p.press("2")  # no work by the due date: nothing is drafted yet, the worker is asked first (opt-in)
    assert p.call.state == "GRIEVANCE_OFFER"
    assert "भत्ते का आवेदन और शिकायत की चिट्ठी बना दें?" in spoken(p.root)
    assert not main.store.get_request(rec["id"]).get("allowance_pdf")
    p.press("2")  # "no": nothing is prepared or sent
    assert p.ended and "कुछ भी तैयार नहीं किया गया और कुछ नहीं भेजा गया" in spoken(p.root)
    after = main.store.get_request(rec["id"])
    assert after["checkins"][-1]["answer"] == "no" and after["checkins"][-1]["demo_date"] is True  # a demo jump
    assert not after.get("allowance_pdf") and not after.get("case", {}).get("grievance")
    assert after["status"] == "overdue" or line.get(f"/api/requests/{rec['id']}").json()["color"] == "red"

    # the same question answered "1" (yes): the allowance application and the complaint letter, for the union
    main._dials.clear()
    out = line.post(f"/api/requests/{rec['id']}/phone-call", json={"which": "due", "jump": True}).json()
    p = Phone(line)
    p.sid = out["sid"]
    p.root = twiml(signed(line, f"/phone/out?c={out['call_id']}", p.base(Direction="outbound-api")))
    p.press("2")
    p.press("1")
    assert p.ended
    after = main.store.get_request(rec["id"])
    assert after["allowance_pdf"] and after["case"]["grievance"]["via"] == "union"


def test_ab_call_mat_karo_on_the_phone_stops_check_in_calls(line):
    rec = phone_receipt(line, 43, frm="+919876500043")
    out = line.post(f"/api/requests/{rec['id']}/phone-call", json={"which": "before"}).json()
    p = Phone(line)
    p.sid = out["sid"]
    p.root = twiml(signed(line, f"/phone/out?c={out['call_id']}", p.base(Direction="outbound-api")))
    p.say("अब कॉल मत करो")
    assert p.ended
    main._dials.clear()
    assert line.post(f"/api/requests/{rec['id']}/phone-call", json={"which": "due"}).status_code == 409


def test_a_check_in_for_a_receipt_deleted_meanwhile_just_hangs_up(line):
    rec = phone_receipt(line, 44, frm="+919876500044")
    out = line.post(f"/api/requests/{rec['id']}/phone-call", json={"which": "before"}).json()
    main.store.delete_request(rec["id"])
    p = Phone(line)
    p.sid = out["sid"]
    root = twiml(signed(line, f"/phone/out?c={out['call_id']}", p.base(Direction="outbound-api")))
    assert root.find("Hangup") is not None


def test_not_picked_up(line):
    out = line.post("/api/phone/call", json={"phone": "+919876500050"}).json()
    r = signed(line, "/phone/status", {"CallSid": out["sid"], "CallStatus": "no-answer", "From": NUMBER})
    assert r.status_code == 204
    me = next(x for x in line.get("/api/phone/live").json()["calls"] if x["id"] == out["call_id"])
    assert me["ended"] and me["outcome"] == "no-answer" and not me["saved"]


# ------------------------------------------------------------------ Odia, through Sarvam
@pytest.fixture
def sarvam(line, monkeypatch):
    heard: list = []  # what Sarvam will "hear" next; an exception means its speech-to-text failed

    async def synthesize(text, lang, timeout=None):
        return f"RIFF-{lang}-{len(text)}".encode()

    async def transcribe(audio, filename, content_type, lang, timeout=None):
        x = heard.pop(0)
        if isinstance(x, Exception):
            raise x
        return {"transcript": x, "language_code": "od-IN", "language_probability": 0.97}

    monkeypatch.setattr(speech, "enabled", lambda: True)
    monkeypatch.setattr(speech, "synthesize", synthesize)
    monkeypatch.setattr(speech, "transcribe", transcribe)
    monkeypatch.setattr(phone, "fetch_recording", lambda url, ext="wav", *a: b"RIFF-answer")
    monkeypatch.setattr(config, "PHONE_LANGUAGES", ["hi", "od"])  # the menu: 1 Hindi, 2 Odia
    line.heard = heard
    return line


def record(p: Phone, digits="", duration="3"):
    """Twilio's request when a <Record> ends: by silence or '#' (digits ''), or a key that ends it."""
    params = {"RecordingUrl": REC_URL, "RecordingDuration": duration, "RecordingSid": "RE" + "a" * 32}
    if digits:
        params["Digits"] = digits
    return p.post(p.action("Record"), **params)


def test_an_odia_call_through_sarvam(sarvam):
    p = Phone(sarvam, 51, frm="+919876500051")
    root = p.ring()
    menu = root.find("Gather")
    assert menu.get("action") == f"{BASE}/phone/lang?c={p.call.id}&s=0" and menu.get("numDigits") == "1"
    assert menu.find("Say") is not None and menu.find("Play") is not None  # Hindi by Twilio, Odia by Sarvam
    p.post(menu.get("action"), Digits="2")
    assert p.call.lang == "od"
    # Odia: the question is played, then a short recording; 1 or 2 ends it on a yes/no question
    plays = [e.text for e in p.root.iter("Play")]
    assert plays and all(u.startswith(BASE + "/phone/audio/") for u in plays)
    audio = sarvam.get(plays[0][len(BASE):])
    assert audio.status_code == 200 and audio.headers["content-type"] == "audio/wav" and audio.content.startswith(b"RIFF-od")
    rec_el = p.root.find("Record")
    assert rec_el.get("finishOnKey") == "12#" and rec_el.get("action").endswith("&rec=1")
    assert p.root.find("Redirect").text.endswith("&silent=1") and p.root.find("Gather") is None
    record(p, digits="1")  # "yes", by key
    assert p.call.state == "REQUEST" and p.call.consent
    assert wait_for(lambda: ("delete", REC_URL) in sarvam.rest)

    sarvam.heard.append("ମୋ ନାମ ରମେଶ, ଜବ୍ କାର୍ଡ ନମ୍ବର OR 12 004 019 003 ସ୍ଲାସ 56, ଗାଁ ରାମପୁର, 14 ଦିନ କାମ ଦରକାର")
    record(p)
    assert p.call.state == "ASK" and p.call.pending == "start_date"
    assert p.root.find("Gather") is None  # spoken first: no keypad yet
    sarvam.heard.append(speech.SpeechError("Sarvam timed out"))
    record(p)
    # not understood once: now the keypad comes first, with the recording as the fallback
    g = p.root.find("Gather")
    assert g is not None and g.get("input") == "dtmf" and p.root.find("Record") is not None
    d = main.now().date() + timedelta(days=2)
    if (d.month, d.day) >= (12, 10):  # inside the sample Odisha pause (10-31 Dec), "yes" would move the start to 1 Jan
        d = d.replace(year=d.year + 1, month=1, day=5)
    p.press(f"{d.day:02d}{d.month:02d}")
    assert p.call.state in ("READBACK", "PAUSE_OFFER"), p.call.state
    while p.call.state in ("READBACK", "PAUSE_OFFER"):
        record(p, digits="1")
    assert p.call.state == "SHARE"
    rid = p.call.request_id
    record(p, digits="2")
    assert p.ended
    rec = main.store.get_request(rid)
    assert rec["lang"] == "od" and rec["channel"] == "phone" and rec["job_card"] == "OR-12-004-019-003/56"
    assert rec["start_date"] == d.isoformat()


def test_odia_silence_and_hangup(sarvam):
    p = Phone(sarvam, 52, frm="+919876500052")
    p.ring()
    p.post(p.root.find("Gather").get("action"), Digits="2")
    p.post(p.root.find("Redirect").text)  # the <Record> heard nothing
    assert not p.ended and p.call.state == "CONSENT"
    record(p, duration="0")  # an empty recording counts as silence too
    assert p.ended
    p2 = Phone(sarvam, 53, frm="+919876500053")
    p2.ring()
    p2.post(p2.root.find("Gather").get("action"), Digits="1")
    assert p2.call.lang == "hi"
    p3 = Phone(sarvam, 54, frm="+919876500054")
    p3.ring()
    p3.post(p3.root.find("Gather").get("action"), Digits="2")
    record(p3, digits="hangup")
    assert p3.ended and p3.call.ended


def test_odia_needs_sarvam_and_the_account_sid(line, monkeypatch):
    monkeypatch.setattr(speech, "enabled", lambda: True)
    assert phone.odia_ok()
    monkeypatch.setattr(config, "TWILIO_ACCOUNT_SID", "")
    assert not phone.odia_ok()  # the answers are fetched from Twilio with the account's credentials
    p = Phone(line, 55)
    assert p.ring().find("Gather").get("action").startswith(BASE + "/phone/turn")  # straight to Hindi, no menu


def test_listen_twiml():
    hi = ET.fromstring(phone.response(phone.listen("<Say>q</Say>", "/phone/turn?c=x", "hi", yes_no=True)))
    g = hi.find("Gather")
    assert g.get("speechTimeout") == "auto" and g.get("numDigits") == "1" and g.get("timeout") == "6"
    od = ET.fromstring(phone.response(phone.listen("<Play>u</Play>", "/phone/turn?c=x", "od", yes_no=False)))
    assert [e.tag for e in od] == ["Play", "Record", "Redirect"]
    assert od.find("Record").get("finishOnKey") == "#" and od.find("Record").get("playBeep") == "false"
    keys = ET.fromstring(phone.response(phone.listen("<Play>u</Play>", "/phone/turn?c=x", "od", False, keys_first=True)))
    assert [e.tag for e in keys] == ["Gather", "Record", "Redirect"]


def test_hindi_by_sarvam_voice_when_asked(line, monkeypatch):
    monkeypatch.setattr(config, "PHONE_TTS", "sarvam")
    monkeypatch.setattr(speech, "enabled", lambda: True)

    async def synthesize(text, lang, timeout=None):
        raise speech.SpeechError("down")

    monkeypatch.setattr(speech, "synthesize", synthesize)
    monkeypatch.setattr(config, "TWILIO_ACCOUNT_SID", "")  # no Odia: no menu
    root = Phone(line, 56).ring()
    assert root.find(".//Say") is not None  # Sarvam failed: Twilio's own Hindi voice takes over


# ------------------------------------------------------------------ the keypad on the web call screen
def test_the_web_call_screen_takes_the_same_keypad(line):
    r = line.post("/api/calls", json={"lang": "hi", "caller_id": "+91 90000 77001"}).json()
    assert r["keypad"] == "yes_no"
    cid = r["call_id"]

    def t(**kw):
        return line.post(f"/api/calls/{cid}/turn", json=kw).json()

    r = t(keys="1")
    assert r["state"] == "REQUEST" and r["keypad"] is None
    r = t(keys="5")  # names can't be typed: not understood, asked again
    assert r["state"] in ("REQUEST", "ASK") and not r["ended"]
    r = t(transcript="मेरा नाम रमेश है, गाँव रामपुर")
    d = start_date()[0]  # past any sample pause (see start_date)
    typed = set()
    while r["state"] == "ASK":
        k = r["keypad"]
        typed.add(k)
        keys = {"job_card": "05*002*014*001*245#", "start_date": f"{d.day:02d}{d.month:02d}#", "days": "14#"}.get(k)
        r = t(keys=keys) if keys else t(transcript="रामपुर")
    assert {"job_card", "start_date", "days"} <= typed
    assert r["state"] == "READBACK" and r["keypad"] == "yes_no"
    r = t(keys="1")
    if r["state"] == "PAUSE_OFFER":
        r = t(keys="1")
    assert r["state"] == "SHARE"
    rec = r["receipt"]
    assert rec["job_card"] == "BH-05-002-014-001/245" and rec["days"] == 14 and rec["start_date"] == d.isoformat()
    assert rec["channel"] == "web"
    r = t(keys="2")
    assert r["ended"] and r["keypad"] is None
    assert line.post(f"/api/calls/{cid}/turn", json={"keys": "12a"}).status_code == 422


def test_a_phone_caller_hears_the_receipt_number_twice(line):
    p = Phone(line, 61, frm="+919876500061")
    p.ring()
    p.say("हाँ")
    p.say(start_date()[1])
    p.say("रामपुर")
    p.press("1")
    if p.call.state == "PAUSE_OFFER":
        p.press("1")
    said = spoken(p.root)
    rid = p.call.request_id
    # v1.5.0: many callers can't write, so the number is read out twice instead of "write it down"
    assert "लिख लीजिए" not in said and "यह आवेदन पंचायत में दें" not in said
    assert "एक बार फिर" in said and said.count(main.P.receipt_slot(rid)["hi_speak"]) == 2


def test_key_presses_show_as_keys_in_the_transcript(line):
    p = Phone(line, 62, frm="+919876500062")
    p.ring()
    p.press("1")
    p.say("मेरा नाम रमेश है")
    words = [x["text"] for x in p.call.transcript if x["who"] == "caller"]
    assert words == ["⌨ 1", "मेरा नाम रमेश है"]
    r = line.post("/api/calls", json={"lang": "hi", "caller_id": "+91 90000 77002"}).json()
    line.post(f"/api/calls/{r['call_id']}/turn", json={"keys": "7"})
    call = main._calls[r["call_id"]]
    assert [x["text"] for x in call.transcript if x["who"] == "caller"] == ["⌨ 7"] and call.state == "CONSENT"


def test_sarvam_audio_for_the_line_expires(monkeypatch, line):
    token = phone.remember_audio(b"RIFF-x")
    assert line.get(f"/phone/audio/{token}.wav").content == b"RIFF-x"
    assert line.get(f"/phone/audio/{token}.mp3").status_code == 404
    monkeypatch.setattr(phone, "AUDIO_SECONDS", -1)  # as if 15 minutes had passed
    assert line.get(f"/phone/audio/{token}.wav").status_code == 404


# ------------------------------------------------------------------ the language menu (1.4.0)
def _scripts(text: str) -> set[str]:
    blocks = {"hi": ("ऀ", "ॿ"), "od": ("଀", "୿"), "te": ("ఀ", "౿"),
              "kn": ("ಀ", "೿")}
    return {c for c, (lo, hi) in blocks.items() for ch in text if lo <= ch <= hi and ch not in "।॥"}


def test_a_line_with_three_languages_asks_which_one_first(line, monkeypatch):
    from app import prompts as P
    monkeypatch.setattr(config, "PHONE_LANGUAGES", ["hi", "te", "kn"])  # no Sarvam here, so no Odia
    p = Phone(line, 81, frm="+919876500081")
    g = p.ring().find("Gather")
    assert g.get("input") == "dtmf" and g.get("numDigits") == "1" and g.get("action") == f"{BASE}/phone/lang?c={p.call.id}&s=0"
    says = g.findall("Say")
    assert [s.get("language") for s in says] == ["hi-IN", "te-IN", "kn-IN"]
    assert [s.get("voice") for s in says] == [config.PHONE_VOICE, config.PHONE_VOICE_TE, config.PHONE_VOICE_KN]
    assert P.DIGITS["hi"][1] in says[0].text and P.DIGITS["te"][2] in says[1].text and P.DIGITS["kn"][3] in says[2].text
    assert not line.rest and not p.call.transcript  # nothing recorded, nothing asked yet
    p.press("2")
    assert p.call.lang == "te"
    g = p.root.find("Gather")
    assert g.get("language") == "te-IN" and g.get("action") == f"{BASE}/phone/turn?c={p.call.id}&s=1"
    assert {s.get("voice") for s in g.iter("Say")} == {config.PHONE_VOICE_TE}
    assert _scripts(spoken(p.root)) == {"te"}  # the consent question, in Telugu only
    p.say("हाँ")  # a Hindi yes on a Telugu call: understood, and the call stays Telugu
    assert p.call.consent and p.call.lang == "te" and _scripts(spoken(p.root)) == {"te"}


@pytest.mark.parametrize("key", ["9", ""])
def test_no_key_or_a_wrong_key_at_the_menu_means_the_first_language(line, monkeypatch, key):
    monkeypatch.setattr(config, "PHONE_LANGUAGES", ["hi", "te", "kn"])
    p = Phone(line, 82 if key else 83)
    p.ring()
    p.press(key) if key else p.silence()
    assert p.call.lang == "hi" and p.root.find("Gather").get("language") == "hi-IN"


def test_a_number_set_up_for_one_language_skips_the_menu(line, monkeypatch):
    monkeypatch.setattr(config, "PHONE_LANGUAGES", ["hi", "te", "kn"])
    p = Phone(line, 84)
    p.root = twiml(signed(line, "/phone/voice?lang=kn", p.base(CallStatus="ringing")))
    g = p.root.find("Gather")
    assert p.call.lang == "kn" and g.get("language") == "kn-IN" and g.get("action") == f"{BASE}/phone/turn?c={p.call.id}&s=0"
    assert _scripts(spoken(p.root)) == {"kn"}
    q = Phone(line, 85)  # Odia isn't offered here (no Sarvam): the menu, as usual
    q.root = twiml(signed(line, "/phone/voice?lang=od", q.base(CallStatus="ringing")))
    assert q.root.find("Gather").get("action") == f"{BASE}/phone/lang?c={q.call.id}&s=0"


def test_with_sarvam_the_menu_offers_odia_too(sarvam, monkeypatch):
    monkeypatch.setattr(config, "PHONE_LANGUAGES", ["hi", "od", "te", "kn"])
    p = Phone(sarvam, 86)
    g = p.ring().find("Gather")
    assert [el.tag for el in g] == ["Say", "Play", "Say", "Say"]  # Odia is Sarvam's voice
    p.press("4")
    assert p.call.lang == "kn" and p.root.find("Gather").get("language") == "kn-IN"


def test_a_telugu_call_by_phone_makes_a_telugu_receipt(line, monkeypatch):
    from app import prompts as P
    from app.dialogue import SAMPLES
    monkeypatch.setattr(config, "PHONE_LANGUAGES", ["te"])  # a Telugu-only number: no menu
    p = Phone(line, 87, frm="+919876500087")
    root = p.ring()
    assert root.find("Gather").get("language") == "te-IN"
    p.say("అవును")
    d = main.now().date() + timedelta(days=2)
    p.say(SAMPLES["te"]["request"][0]["text"].format(d=d.day, month=P.MONTHS["te"][d.month - 1]))
    assert p.call.state == "READBACK", p.call.state
    said = spoken(p.root)
    assert _scripts(said.replace("రమేష్", "").replace("సునీత", "").replace("రామాపురం", "")) == {"te"}
    assert P.DIGITS["te"][0] in said and "AP-03" not in said  # the job card read digit by digit, in Telugu
    rid = finish(p)
    rec = main.store.get_request(rid)
    assert rec["lang"] == "te" and rec["state"] == "Andhra Pradesh" and rec["channel"] == "phone"
    assert rec["job_card"] == "AP-03-021-007-015/428" and rec["village"] == "రామాపురం"


def test_config_says_which_languages_the_phone_line_can_take(line, monkeypatch):
    monkeypatch.setattr(config, "PHONE_LANGUAGES", ["hi", "te", "kn"])
    langs = {x["code"]: x["phone"] for x in line.get("/api/config").json()["languages"]}
    assert langs == {"hi": True, "od": False, "te": True, "kn": True}
    r = line.post("/api/phone/call", json={"phone": "+91 98765 00088", "lang": "od"})
    assert r.status_code == 400 and "Odia" in r.json()["detail"]


# ------------------------------------------------------------------ v1.6.0: a caller who already has a receipt
def test_a_returning_caller_is_greeted_by_name_on_the_phone(line):
    rec = phone_receipt(line, 4601, frm="+919812340001")
    main.store.put_settings({"greet_returning": "phone"})
    p = Phone(line, 4602, frm="+919812340001")
    p.ring()
    name = rec["names"][0]["name"]
    assert p.call.state == "RETURNING" and p.call.returning == rec["id"]
    assert rec["id"] not in spoken(p.root)  # nothing about the receipt before the name check
    p.press("1")  # yes, it's me
    assert p.call.state == "RETURNING_NEW" and "आपकी रसीद" in spoken(p.root) and "काम मिलने" in spoken(p.root)
    p.press("1")  # ask again: this yes is the consent
    assert p.call.state == "REQUEST" and p.call.consent
    other = Phone(line, 4603, frm="+919812340002")
    other.ring()
    assert other.call.state == "CONSENT" and name not in spoken(other.root)
