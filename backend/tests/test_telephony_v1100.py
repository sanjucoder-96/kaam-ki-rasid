"""v1.10.0: the telephony seam. Twilio stays the default; Exotel places an outbound call per its Voice API v1
(POST /v1/Accounts/{sid}/Calls/connect). Exotel is exercised against a mock transport here, not a live account."""
import os
import tempfile
from urllib.parse import parse_qs

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="kkr-test-"))

import httpx  # noqa: E402
import pytest  # noqa: E402

from app import config, phone, telephony  # noqa: E402

CREDS = dict(sid="kkrdemo1", api_key="key123", api_token="tok456", caller_id="08047112345", app_id="98765")


def exotel(handler):
    seen = []

    def wrapped(request: httpx.Request):
        seen.append(request)
        return handler(request)
    return telephony.ExotelProvider(**CREDS, transport=httpx.MockTransport(wrapped)), seen


def test_default_provider_is_twilio(monkeypatch):
    monkeypatch.setattr(config, "TELEPHONY_PROVIDER", "")
    assert isinstance(telephony.provider(), telephony.TwilioProvider)
    assert isinstance(telephony.provider("nonsense"), telephony.TwilioProvider)
    assert isinstance(telephony.provider("EXOTEL"), telephony.ExotelProvider)


def test_twilio_adapter_uses_the_existing_dialer(monkeypatch):
    calls = []
    monkeypatch.setattr(phone, "dial", lambda to, a, s: calls.append((to, a, s)) or "CA123")
    assert telephony.TwilioProvider().place_call("+919812345678", "https://x/a", "https://x/s") == "CA123"
    assert calls == [("+919812345678", "https://x/a", "https://x/s")]


def test_exotel_request_matches_the_v1_connect_api():
    p, seen = exotel(lambda r: httpx.Response(200, json={"Call": {"Sid": "a1b2c3d4", "Status": "in-progress"}}))
    assert p.place_call("98123 45678", status_url="https://kkr.example.org/phone/status") == "a1b2c3d4"
    (req,) = seen
    assert req.method == "POST"
    assert str(req.url) == "https://api.exotel.com/v1/Accounts/kkrdemo1/Calls/connect"
    assert req.headers["authorization"] == httpx.BasicAuth("key123", "tok456")._auth_header
    form = {k: v[0] for k, v in parse_qs(req.content.decode()).items()}
    assert form["From"] == "+919812345678"
    assert form["CallerId"] == "08047112345"
    assert form["Url"] == "http://my.exotel.com/kkrdemo1/exoml/start_voice/98765"
    assert form["CallType"] == "trans"
    assert form["StatusCallback"] == "https://kkr.example.org/phone/status"


def test_exotel_xml_answer_is_understood():
    p, _ = exotel(lambda r: httpx.Response(200, text="<TwilioResponse><Call><Sid>abc999</Sid></Call></TwilioResponse>"))
    assert p.place_call("+919812345678") == "abc999"


@pytest.mark.parametrize("handler,why", [
    (lambda r: httpx.Response(401, json={"RestException": {"Message": "Authentication failed"}}), "HTTP 401"),
    (lambda r: httpx.Response(200, json={"Call": {}}), "without a call id"),
    (lambda r: (_ for _ in ()).throw(httpx.ConnectTimeout("slow")), "could not be reached"),
])
def test_exotel_failures_say_why_without_secrets(handler, why):
    p, _ = exotel(handler)
    with pytest.raises(telephony.TelephonyError) as e:
        p.place_call("+919812345678")
    assert why in str(e.value) and "tok456" not in str(e.value)


def test_exotel_needs_all_settings_and_a_real_number():
    with pytest.raises(telephony.TelephonyError, match="not set up"):
        telephony.ExotelProvider(sid="x", api_key="", api_token="", caller_id="", app_id="").place_call("+919812345678")
    p, seen = exotel(lambda r: httpx.Response(200, json={"Call": {"Sid": "z"}}))
    with pytest.raises(telephony.TelephonyError, match="Not a phone number"):
        p.place_call("hello")
    assert seen == []
