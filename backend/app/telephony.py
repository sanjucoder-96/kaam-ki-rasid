"""Telephony providers behind one seam (v1.10.0): Twilio (the phone line the app runs today) and Exotel (an Indian
cloud telephony provider with Indian virtual numbers, "ExoPhones").

Why a seam: a public helpline in India is best served on an Indian number from an Indian carrier, at Indian per-minute
prices, with the call data kept in India. The dialogue, the receipt and the record book do not care who carries the
call; only "place a call" and "where status updates arrive" differ. TELEPHONY_PROVIDER picks the carrier for calls the
app places (twilio by default).

What each adapter does today:
  Twilio  - the full voice line: inbound and outbound calls, speech and keypad answers (TwiML), recording.
  Exotel  - places an outbound call that connects the worker to an Exotel call flow (Voice API v1
            POST /v1/Accounts/{sid}/Calls/connect, Basic auth with API key and token) and reports the call's Sid;
            status updates come back to StatusCallback. Running the spoken dialogue itself on Exotel is the next step
            (Exotel's streaming voice-bot applet sends call audio over a WebSocket to the same speech pipeline).
"""
from __future__ import annotations

import json
import re

import httpx

from . import config, phone


class TelephonyError(RuntimeError):
    """The provider refused or could not be reached; the message says why, without secrets."""


class TwilioProvider:
    name = "twilio"

    def configured(self) -> bool:
        return phone.can_dial()

    def place_call(self, to: str, answer_url: str, status_url: str) -> str:
        return phone.dial(to, answer_url, status_url)


class ExotelProvider:
    name = "exotel"

    def __init__(self, sid: str = "", api_key: str = "", api_token: str = "", caller_id: str = "", app_id: str = "",
                 host: str = "", transport: httpx.BaseTransport | None = None):
        self.sid = sid or config.EXOTEL_SID
        self.api_key = api_key or config.EXOTEL_API_KEY
        self.api_token = api_token or config.EXOTEL_API_TOKEN
        self.caller_id = caller_id or config.EXOTEL_CALLER_ID
        self.app_id = app_id or config.EXOTEL_APP_ID
        self.host = (host or config.EXOTEL_HOST or "api.exotel.com").removeprefix("https://").strip("/")
        self.transport = transport

    def configured(self) -> bool:
        return all((self.sid, self.api_key, self.api_token, self.caller_id, self.app_id))

    def flow_url(self) -> str:
        return f"http://my.exotel.com/{self.sid}/exoml/start_voice/{self.app_id}"

    def place_call(self, to: str, answer_url: str = "", status_url: str = "") -> str:
        """Ring `to`, then run the Exotel flow (answer_url is Twilio's idea; Exotel's flow lives in App Bazaar)."""
        if not self.configured():
            raise TelephonyError("Exotel is not set up (EXOTEL_SID, EXOTEL_API_KEY, EXOTEL_API_TOKEN, "
                                 "EXOTEL_CALLER_ID, EXOTEL_APP_ID)")
        number = phone.e164(to)
        if not number:
            raise TelephonyError("Not a phone number")
        form = {"From": number, "CallerId": self.caller_id, "Url": self.flow_url(), "CallType": "trans",
                "TimeLimit": "600", "TimeOut": "30"}
        if status_url:
            form["StatusCallback"] = status_url
            form["StatusCallbackEvents[0]"] = "terminal"
        url = f"https://{self.host}/v1/Accounts/{self.sid}/Calls/connect"
        try:
            with httpx.Client(transport=self.transport, timeout=10, auth=(self.api_key, self.api_token)) as c:
                r = c.post(url, data=form, headers={"Accept": "application/json"})
        except httpx.HTTPError as e:
            raise TelephonyError(f"Exotel could not be reached ({type(e).__name__})") from e
        if r.status_code >= 400:
            raise TelephonyError(f"Exotel refused the call (HTTP {r.status_code})")
        sid = _call_sid(r.text)
        if not sid:
            raise TelephonyError("Exotel answered without a call id")
        return sid


def _call_sid(body: str) -> str | None:
    """Call.Sid from Exotel's JSON answer; older accounts answer in XML (<Call><Sid>...</Sid>)."""
    try:
        return str(json.loads(body)["Call"]["Sid"]) or None
    except (ValueError, KeyError, TypeError):
        m = re.search(r"<Sid>\s*([A-Za-z0-9]+)\s*</Sid>", body or "")
        return m.group(1) if m else None


PROVIDERS = {"twilio": TwilioProvider, "exotel": ExotelProvider}


def provider(name: str | None = None):
    """The carrier for calls the app places: TELEPHONY_PROVIDER (twilio, exotel); Twilio if unset or unknown."""
    return PROVIDERS.get((name or config.TELEPHONY_PROVIDER or "twilio").lower(), TwilioProvider)()
