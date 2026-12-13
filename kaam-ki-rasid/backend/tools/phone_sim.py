"""Rehearse the phone line without a phone or a Twilio account: this script plays Twilio's part.

It sends the same signed webhooks Twilio would send to a running Kaam Ki Rasid, prints what the caller would hear,
and sends back what you type. The call also shows up live on the dashboard (Receipts tab), so a rehearsal looks
like the real thing. Only the Python standard library is needed.

Run it inside the app's container, so it signs with the token the app has:

    docker compose exec app python tools/phone_sim.py --url http://localhost:8000

Never `export TWILIO_AUTH_TOKEN=...` (or `$env:TWILIO_AUTH_TOKEN=...`) in the terminal you start Docker Compose
from: Compose takes a token set in the terminal over the one in .env, so the app would get it instead of the real
one. A rehearsal that passes here only shows that this script and the app use the same token; whether Twilio signs
with that token is what tools/twilio_check.py checks.

Type what the caller says (Hindi in Devanagari or Latin script), or:
    k:1          press keys (k:05*002*014*001*245 for a job card, k:1412 for 14 Dec, k:14 for 14 days)
    (empty)      stay silent
    q            hang up
--script "हाँ|मेरा नाम रमेश है ...|k:1" answers from a list instead of asking.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import os
import secrets
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from urllib.parse import urlencode, urljoin, urlsplit


def sign(token: str, url: str, params: dict) -> str:
    s = url + "".join(k + params[k] for k in sorted(params))
    return base64.b64encode(hmac.new(token.encode(), s.encode("utf-8"), hashlib.sha1).digest()).decode()


def post(url: str, signed_url: str, token: str, params: dict) -> ET.Element | None:
    body = urlencode(params).encode()
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "Content-Type": "application/x-www-form-urlencoded", "X-Twilio-Signature": sign(token, signed_url, params)})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            text = r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        sys.exit(f"The app answered {e.code}: {e.read()[:200]!r}. Is --token the app's TWILIO_AUTH_TOKEN, and "
                 f"--public the address the app is reached on? The app's log says which URLs it checked.")
    return ET.fromstring(text) if text.strip() else None


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", default="http://localhost:8080", help="where the app runs")
    ap.add_argument("--public", help="the address Twilio would use (the app's public address); default: --url")
    ap.add_argument("--token", default=os.environ.get("TWILIO_AUTH_TOKEN", ""), help="default: $TWILIO_AUTH_TOKEN")
    ap.add_argument("--from", dest="frm", default="+919876543210", help="the caller's number")
    ap.add_argument("--script", help="answers separated by |, instead of typing them")
    ap.add_argument("--lang", default="", help="call /phone/voice?lang=<this> (hi, te, kn), as a one-language number does")
    a = ap.parse_args()
    if not a.token:
        sys.exit("Set TWILIO_AUTH_TOKEN (the same value the app was started with) or pass --token.")
    local, public = a.url.rstrip("/"), (a.public or a.url).rstrip("/")
    answers = a.script.split("|") if a.script else None
    sid = "CA" + secrets.token_hex(16)
    base = {"AccountSid": "AC" + "0" * 32, "CallSid": sid, "From": a.frm, "To": "+15005550006",
            "CallStatus": "in-progress", "Direction": "inbound", "CallerName": ""}

    def hit(path: str, **extra) -> ET.Element | None:
        signed_url = urljoin(public + "/", path)
        target = urlsplit(signed_url)
        origin = urlsplit(public)
        if (target.scheme, target.netloc) != (origin.scheme, origin.netloc):
            sys.exit("The app returned a callback on a different origin. Check its public URL.")
        local_url = local + target.path + ("?" + target.query if target.query else "")
        return post(local_url, signed_url, a.token, {**base, **extra})

    root = hit("/phone/voice" + (f"?lang={a.lang}" if a.lang else ""), CallStatus="ringing")
    while root is not None:
        for el in root.iter():
            if el.tag == "Say":
                print("📞", (el.text or "").strip())
            elif el.tag == "Play":
                print("📞 [Sarvam audio]", el.text)
        if root.find("Hangup") is not None:
            print("— the line hung up —")
            hit("/phone/status", CallStatus="completed")
            return
        g = root.find("Gather")
        if g is None:
            print("— no question to answer (Odia answers need a real recording: use Hindi here) —")
            hit("/phone/status", CallStatus="completed")
            return
        if answers is not None:
            said = answers.pop(0) if answers else "q"
            print("🗣", said or "(silence)")
        else:
            try:
                said = input("🗣 ").strip()
            except EOFError:
                said = "q"
        if said == "q":
            hit("/phone/status", CallStatus="completed")
            print("— you hung up —")
            return
        action = g.get("action")
        if said.startswith("k:"):
            root = hit(action, Digits=said[2:].strip().rstrip("#"))
        elif said:
            root = hit(action, SpeechResult=said, Confidence="0.9")
        else:
            root = hit(action)


if __name__ == "__main__":
    main()
