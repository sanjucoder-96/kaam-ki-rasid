"""Check the phone line without making a call: is the token the one Twilio signs with, does Twilio call the right
URL, and does the app accept a request signed exactly the way Twilio signs it?

Run it inside the app's container, so it checks the token the app really has:

    docker compose exec app python tools/twilio_check.py

(Without Docker: python backend/tools/twilio_check.py, with the app running.) It asks for:
  - the Auth Token shown in Twilio Console > Account Info (typed in hidden; Enter skips), and
  - the Account SID shown next to it (Enter skips the Twilio lookup).

What it does, in order:
  1. The app's token (TWILIO_AUTH_TOKEN here): is it shaped like an Auth Token (32 characters, 0-9 a-f)?
  2. Is it the same as the Console's Auth Token? Twilio signs every webhook with the PRIMARY Auth Token only.
  3. Reads your number's settings from Twilio (read-only, free): the Voice URL and method Twilio will use.
  4. Sends one request shaped like Twilio's (all of Twilio's fields, signed with the Console's token over exactly
     that Voice URL) through your tunnel, checks the TwiML that comes back, then closes the test call.
     No call is placed and nothing is saved: the test caller never says yes.

It never prints the token, and prints phone numbers with the middle hidden. Only the Python standard library is
used, so it runs in the app's Docker image as it is.

Options: --url <Voice URL> (skip the Twilio lookup), --sid <Account SID>, --number <last digits> (which of your
numbers), --skip-console-token, --no-request.

v1.5.0, a new tunnel address (a quick tunnel gets a new one every time cloudflared starts):

    docker compose exec app python tools/twilio_check.py --fix https://<new-address>.trycloudflare.com

sets the number's "A call comes in" to <address>/phone/voice?lang=hi (HTTP POST) and "Call status changes" to
<address>/phone/status, after you type yes, then checks it as above. --lang te (or kn, od) for another language,
--lang menu for the "press 1 for Hindi" menu (one more step of a trial call's 10). This is the only change the tool
ever makes to your Twilio account, and only with --fix.
"""
from __future__ import annotations

import argparse
import base64
import getpass
import hashlib
import hmac
import ipaddress
import json
import os
import re
import secrets
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from urllib.parse import urlencode, urljoin, urlsplit, urlunsplit

API = "https://api.twilio.com/2010-04-01"
problems: list[str] = []


def say(mark: str, text: str) -> None:
    print(f"[{mark:4}] {text}")
    if mark == "FAIL":
        problems.append(text)


# ---------------------------------------------------------------- Twilio's signing, as in Twilio's own SDKs
def signature(token: str, url: str, params: list[tuple[str, str]]) -> str:
    """base64(HMAC-SHA1(token, URL + every POST field's name and value, names sorted)), like RequestValidator."""
    by_name: dict[str, list[str]] = {}
    for k, v in params:
        by_name.setdefault(k, []).append(v)
    s = url + "".join(k + v for k in sorted(by_name) for v in sorted(set(by_name[k])))
    return base64.b64encode(hmac.new(token.encode(), s.encode("utf-8"), hashlib.sha1).digest()).decode()


def token_problem(t: str) -> str | None:
    if t[:1] in "'\"" or t[-1:] in "'\"":
        return "it has quote marks around it"
    if any(c.isspace() for c in t):
        return "it has a space or a line break in it"
    if not re.fullmatch(r"[0-9a-fA-F]{32}", t):
        return (f"it is {len(t)} characters long; an Auth Token is 32 characters of 0-9 and a-f (an API key secret "
                f"or a test script's placeholder is not the Auth Token)")
    return None


def masked(number: str) -> str:
    d = re.sub(r"[^\d+]", "", number or "")
    return d[:3] + "*" * max(0, len(d) - 7) + d[-4:] if len(d) > 7 else "(hidden)"


# ---------------------------------------------------------------- HTTP
def http(method: str, url: str, data: bytes | None = None, headers: dict | None = None, timeout: float = 20):
    """(status, headers, body bytes, seconds); status 0 if the address could not be reached."""
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    t = time.time()
    try:
        with _opener.open(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read(), time.time() - t
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers or {}), e.read(), time.time() - t
    except (urllib.error.URLError, OSError) as e:
        return 0, {}, str(getattr(e, "reason", e)).encode(), time.time() - t


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **kw):  # a redirect is a finding of its own: Twilio should get the answer directly
        return None


_opener = urllib.request.build_opener(NoRedirect)


def twilio_post(path: str, sid: str, token: str, fields: dict):
    auth = base64.b64encode(f"{sid}:{token}".encode()).decode()
    status, _, body, _ = http("POST", f"{API}/Accounts/{sid}{path}", data=urlencode(fields).encode(),
                              headers={"Authorization": f"Basic {auth}",
                                       "Content-Type": "application/x-www-form-urlencoded"})
    try:
        return status, json.loads(body or b"{}")
    except ValueError:
        return status, {}


def fix_target(address: str, lang: str) -> tuple[str | None, str | None]:
    """(the Voice URL, the status URL) for --fix, or (None, why not)."""
    p = urlsplit((address or "").strip())
    host = (p.hostname or "").lower()
    if p.scheme != "https" or not host:
        return None, "--fix needs the tunnel's https address, e.g. https://abc-def.trycloudflare.com"
    if host == "localhost" or _private_ip(host):
        return None, f"--fix: {host} is not reachable from Twilio. Use the https address cloudflared prints."
    base = urlunsplit(("https", p.netloc, "", "", ""))
    lang = (lang or "hi").lower()
    if lang not in ("hi", "od", "te", "kn", "menu"):
        return None, "--lang must be hi, od, te, kn or menu"
    return base + "/phone/voice" + ("" if lang == "menu" else f"?lang={lang}"), base + "/phone/status"


def apply_fix(sid: str, token: str, n: dict, voice_url: str, status_url: str, yes: bool) -> bool:
    """Point the number (or the TwiML App it uses) at this app. Asks first unless --yes."""
    target = f"/Applications/{n['voice_application_sid']}.json" if n.get("voice_application_sid") \
        else f"/IncomingPhoneNumbers/{n.get('sid')}.json"
    print(f"         --fix: 'A call comes in' -> POST {voice_url}")
    print(f"                'Call status changes' -> POST {status_url}")
    if not yes and input("         Change it in your Twilio account now? Type yes: ").strip().lower() != "yes":
        say("INFO", "Not changed.")
        return False
    status, data = twilio_post(target, sid, token, {"VoiceUrl": voice_url, "VoiceMethod": "POST",
                                                    "StatusCallback": status_url, "StatusCallbackMethod": "POST"})
    if status != 200 or data.get("voice_url") != voice_url:
        say("FAIL", f"Twilio did not take the change (HTTP {status or 'no answer'}). Set it by hand: Phone Numbers > "
                    f"your number > Voice Configuration > A call comes in: Webhook, {voice_url}, HTTP POST.")
        return False
    say("OK", "Changed. Twilio now calls the app at the new address.")
    return True


def twilio_get(path: str, sid: str, token: str):
    auth = base64.b64encode(f"{sid}:{token}".encode()).decode()
    status, _, body, _ = http("GET", f"{API}/Accounts/{sid}{path}", headers={"Authorization": f"Basic {auth}"})
    try:
        return status, json.loads(body or b"{}")
    except ValueError:
        return status, {}


# ---------------------------------------------------------------- the checks
def _private_ip(host: str) -> bool:
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return False
    return ip.is_private or ip.is_loopback or ip.is_unspecified or ip.is_link_local


def check_voice_url(url: str, method: str) -> bool:
    """What Twilio will request when the number is called. True if the app can answer it."""
    ok = True
    if not url:
        say("FAIL", "The number has no Voice URL ('A call comes in' is empty), so Twilio never calls the app.")
        return False
    if url != url.strip() or " " in url:
        say("FAIL", "The Voice URL has a space in it. Paste it again without spaces.")
        ok = False
    p = urlsplit(url.strip())
    host = (p.hostname or "").lower()
    if host.endswith(("twilio.com", "twil.io")):
        say("FAIL", f"The number runs something on Twilio ({host}: a TwiML Bin, Studio Flow or Function), not this "
                    f"app. Set 'A call comes in' to Webhook, https://<your tunnel>/phone/voice, HTTP POST.")
        return False
    if host == "localhost" or _private_ip(host):
        say("FAIL", f"The Voice URL points at {host}, which Twilio can't reach. Use the tunnel's https address.")
        ok = False
    if p.scheme != "https":
        say("WARN", "The Voice URL starts with http://. Use the https:// address cloudflared prints.")
    if p.path.rstrip("/") != "/phone/voice":
        say("FAIL", f"The Voice URL's path is {p.path or '/'!r}; it must be /phone/voice (optionally ?lang=hi).")
        ok = False
    if p.fragment:
        say("INFO", "The Voice URL has a #... part (connection overrides). Twilio doesn't sign it; that's fine.")
    if (method or "POST").upper() != "POST":
        say("FAIL", f"'A call comes in' uses HTTP {method}. The app answers HTTP POST only: change it to POST.")
        ok = False
    if host.endswith("trycloudflare.com"):
        say("INFO", "A quick tunnel: its address changes every time cloudflared restarts. Paste the new address "
                    "into Twilio (and into the app's Settings for the QR codes) each time.")
    return ok


def rehearse(voice_url: str, token: str, to: str, status_url: str | None, token_is_console: bool,
             sid: str = "") -> None:
    """One request shaped like Twilio's first webhook of an incoming call, signed over the exact Voice URL."""
    url = urlunsplit(urlsplit(voice_url.strip())._replace(fragment=""))  # Twilio never signs or sends the #part
    call_sid = "CA" + secrets.token_hex(16)
    caller = "+919000000099"  # a made-up caller; the test call never consents, so nothing is saved
    account = sid if re.fullmatch(r"AC[0-9a-fA-F]{32}", sid or "") else "AC" + "0" * 32
    params = [("AccountSid", account), ("ApiVersion", "2010-04-01"), ("CallSid", call_sid),
              ("CallStatus", "ringing"),
              ("CallToken", '{"parentCallInfoToken":"eyJhbGciOiJFUzI1NiJ9.e30.c2ln","identityHeaderTokens":[]}'),
              ("Called", to), ("CalledCity", ""), ("CalledCountry", "US"), ("CalledState", ""), ("CalledZip", ""),
              ("Caller", caller), ("CallerCity", ""), ("CallerCountry", "IN"), ("CallerState", ""), ("CallerZip", ""),
              ("Direction", "inbound"), ("From", caller), ("FromCity", ""), ("FromCountry", "IN"), ("FromState", ""),
              ("FromZip", ""), ("To", to), ("ToCity", ""), ("ToCountry", "US"), ("ToState", ""), ("ToZip", "")]
    headers = {"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8", "User-Agent": "TwilioProxy/1.1",
               "X-Twilio-Signature": signature(token, url, params)}
    status, h, body, secs = http("POST", url, urlencode(params).encode(), headers, timeout=15)
    which = "the Console's Auth Token" if token_is_console else "the app's own token (not the Console's)"
    if status == 0:
        say("FAIL", f"Could not reach the Voice URL ({body.decode(errors='replace')[:120]}). Is cloudflared running, "
                    f"and is this today's tunnel address?")
        return
    if status in (301, 302, 303, 307, 308):
        say("FAIL", f"The Voice URL answers with a redirect ({status} to {h.get('Location', '?')}). Twilio would "
                    f"follow it with a signature made for the old address. Save the final address in Twilio.")
        return
    if status == 403:
        say("FAIL", f"The app refused a request signed like Twilio's ({which}, over the exact Voice URL): 403 bad "
                    f"signature. The app's log has a 'Twilio webhook refused' line listing the URLs it tried. If the "
                    f"Voice URL is among them, the app's TWILIO_AUTH_TOKEN is not this token.")
        return
    if status == 404:
        say("FAIL", "The app answered 404: the phone line is off (TWILIO_AUTH_TOKEN empty in the container), or "
                    "the tunnel points at something else.")
        return
    if status != 200:
        say("FAIL", f"The Voice URL answered HTTP {status}: {body[:160].decode(errors='replace')}")
        return
    ctype = h.get("Content-Type") or h.get("content-type") or ""
    try:
        root = ET.fromstring(body)
    except ET.ParseError as e:
        say("FAIL", f"HTTP 200, but not valid XML ({e}). Twilio would say 'an application error has occurred'.")
        return
    if root.tag != "Response" or "xml" not in ctype:
        say("FAIL", f"HTTP 200 but not TwiML (root <{root.tag}>, Content-Type {ctype!r}).")
        return
    say("OK", f"The app accepted a request signed with {which} for exactly this Voice URL and answered TwiML in "
              f"{secs:.1f} s.")
    if not token_is_console:
        say("WARN", "That only proves the app and this check share a token. Run it again and paste the Console's "
                    "Auth Token to prove Twilio's real signature will pass.")
    if secs > 10:
        say("WARN", f"The answer took {secs:.1f} s; Twilio gives up after 15 s. Later turns with an LLM can be slower.")
    first = next((el.text for el in root.iter("Say") if el.text), "")
    if first:
        print(f"         The caller would hear first: {first.strip()[:90]}")
    if root.find(".//Gather") is None and root.find(".//Record") is None:
        say("WARN", "The answer asks nothing (no <Gather>): the call would end here.")
    u = urlsplit(url)
    base = f"{u.scheme}://{u.hostname}"
    for el in root.iter():
        target = el.get("action") or (el.text if el.tag in ("Play", "Redirect") else None)
        if not target:
            continue
        absolute = urljoin(url, target.strip())
        t = urlsplit(absolute)
        if (t.scheme, t.hostname) != (u.scheme, u.hostname):
            say("FAIL", f"<{el.tag}> points at {t.scheme}://{t.netloc}{t.path}, which is not the address Twilio "
                        f"uses ({base}).")
        elif el.tag == "Play":
            ps, ph, pb, _ = http("GET", absolute, timeout=10)
            if ps == 200 and pb:
                say("OK", "Twilio can fetch the Sarvam voice file the answer plays.")
            else:
                say("FAIL", f"Twilio could not fetch the voice file the answer plays (HTTP {ps}).")
    # close the test call the way Twilio does when a caller hangs up
    surl = (status_url or "").strip() or urljoin(url, "/phone/status")
    done = [("AccountSid", account), ("CallSid", call_sid), ("CallStatus", "completed"),
            ("Direction", "inbound"), ("From", caller), ("To", to)]
    ss, _, _, _ = http("POST", surl, urlencode(done).encode(),
                       {"Content-Type": "application/x-www-form-urlencoded", "X-Twilio-Signature":
                        signature(token, surl, done)}, timeout=15)
    if ss in (200, 204):
        say("OK", "The status callback address works too (the test call is closed).")
    else:
        say("WARN", f"The status callback {urlsplit(surl).path} answered HTTP {ss or 'nothing'}; the test call "
                    f"stays on the live panel for a few minutes. Harmless.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", help="the Voice URL exactly as saved in Twilio (skips the Twilio lookup)")
    ap.add_argument("--sid", default=os.environ.get("TWILIO_ACCOUNT_SID", ""), help="Account SID (AC...)")
    ap.add_argument("--number", default="", help="the last digits of the Twilio number to check, if you have several")
    ap.add_argument("--skip-console-token", action="store_true", help="don't ask for the Console's Auth Token")
    ap.add_argument("--no-request", action="store_true", help="don't send the signed test request")
    ap.add_argument("--fix", metavar="TUNNEL", help="set the number's Voice URL to this https address (asks first)")
    ap.add_argument("--lang", default="hi", help="with --fix: hi (default), te, kn, od, or menu")
    ap.add_argument("--yes", action="store_true", help="with --fix: don't ask before changing it")
    a = ap.parse_args()
    fix_voice, fix_status = fix_target(a.fix, a.lang) if a.fix else (None, None)
    if a.fix and not fix_voice:
        print(fix_status)
        sys.exit(2)

    print("1. The token the app uses (TWILIO_AUTH_TOKEN where this runs)")
    app_token = (os.environ.get("TWILIO_AUTH_TOKEN") or "").strip()
    if not app_token:
        say("INFO", "TWILIO_AUTH_TOKEN is empty here. Inside the app's container that means the phone line is off; "
                    "run this with: docker compose exec app python tools/twilio_check.py")
    elif token_problem(app_token):
        say("FAIL", f"TWILIO_AUTH_TOKEN can't be the token Twilio signs with: {token_problem(app_token)}.")
    else:
        say("OK", "TWILIO_AUTH_TOKEN is set and shaped like an Auth Token (32 characters, 0-9 a-f).")

    print("\n2. Is it the Auth Token Twilio signs with?")
    console = ""
    if not a.skip_console_token:
        print("   Open Twilio Console > Account Info (the home page), click Show next to Auth Token and copy it.")
        console = getpass.getpass("   Paste it here (hidden; Enter to skip): ").strip()
    if not console:
        say("INFO", "Skipped. Without it this check can't tell a wrong token from a right one.")
    elif token_problem(console):
        say("FAIL", f"What you pasted is not an Auth Token: {token_problem(console)}.")
        console = ""
    elif app_token:
        if hmac.compare_digest(console.encode(), app_token.encode()):
            say("OK", "The app's token is the same as the Console's Auth Token.")
        else:
            say("FAIL", "The app's token is DIFFERENT from the Console's Auth Token. This alone gives every real call "
                        "'403 bad signature'. Put the Console's token in .env as TWILIO_AUTH_TOKEN, make sure no "
                        "TWILIO_AUTH_TOKEN is set in your terminal (it would win over .env), then run "
                        "docker compose up -d --force-recreate")
    token = console or app_token

    print("\n3. What Twilio will call (read from your Twilio account; nothing is changed)")
    voice_url, voice_method, status_url, to = a.url or "", "POST", None, "+15005550006"
    sid = a.sid.strip()
    if not voice_url and not sid:
        sid = input("   Account SID (AC..., next to the Auth Token; Enter to skip): ").strip()
    if fix_voice and not sid:
        say("FAIL", "--fix needs the Account SID (--sid AC..., or TWILIO_ACCOUNT_SID) to change the number.")
    if voice_url:
        say("INFO", "Using the Voice URL given with --url.")
        check_voice_url(voice_url, "POST")
    elif not sid:
        say("INFO", "Skipped. You can pass the Voice URL instead: --url 'https://<tunnel>/phone/voice?lang=hi'")
    elif not re.fullmatch(r"AC[0-9a-fA-F]{32}", sid):
        say("FAIL", "That is not an Account SID (AC followed by 32 characters of 0-9 a-f).")
    elif not token:
        say("INFO", "No token to read the account with; skipped.")
    else:
        status, data = twilio_get("/IncomingPhoneNumbers.json?PageSize=50", sid, token)
        if status in (401, 403):
            say("FAIL", "Twilio refused this Account SID with this token: the token belongs to another account "
                        "(or another project in your Twilio login), or it is not an Auth Token.")
        elif status != 200:
            say("FAIL", f"Could not read the account from Twilio (HTTP {status or 'no answer'}).")
        else:
            nums = [n for n in data.get("incoming_phone_numbers", []) if n.get("phone_number", "").endswith(a.number)]
            if not nums:
                say("FAIL", "This account has no phone number" + (f" ending in {a.number}" if a.number else "") +
                            ". The number you call must belong to the account whose token the app has.")
            else:
                say("OK", f"The token works for this account, which owns {len(nums)} matching number(s).")
                if len(nums) > 1:
                    say("INFO", "More than one number: checking the first. Pick another with --number <last digits>.")
                n = nums[0]
                to = n.get("phone_number") or to
                voice_url, voice_method = n.get("voice_url") or "", n.get("voice_method") or "POST"
                status_url = n.get("status_callback") or None
                if n.get("voice_application_sid"):
                    s2, app = twilio_get(f"/Applications/{n['voice_application_sid']}.json", sid, token)
                    if s2 == 200:
                        voice_url, voice_method = app.get("voice_url") or "", app.get("voice_method") or "POST"
                        status_url = app.get("status_callback") or status_url
                        say("INFO", "The number uses a TwiML App; its Voice URL is the one that counts.")
                print(f"         Number {masked(to)}: 'A call comes in' -> {voice_method} {voice_url or '(empty)'}")
                if status_url:
                    print(f"         Call status changes -> {n.get('status_callback_method') or 'POST'} {status_url}")
                if fix_voice and (voice_url != fix_voice or (voice_method or "POST").upper() != "POST"):
                    if apply_fix(sid, token, n, fix_voice, fix_status, a.yes):
                        voice_url, voice_method, status_url = fix_voice, "POST", fix_status
                elif fix_voice:
                    say("OK", "--fix: the number already points at that address.")
                check_voice_url(voice_url, voice_method)

    print("\n4. A request shaped and signed exactly like Twilio's (no call is placed)")
    if a.no_request:
        say("INFO", "Skipped (--no-request).")
    elif not voice_url:
        say("INFO", "Skipped: no Voice URL (step 3).")
    elif not token:
        say("INFO", "Skipped: no token to sign with.")
    else:
        rehearse(voice_url, token, to, status_url, token_is_console=bool(console), sid=sid)

    print()
    if problems:
        print(f"{len(problems)} problem(s) to fix, in this order:")
        for i, p in enumerate(problems, 1):
            print(f"  {i}. {p}")
        sys.exit(1)
    if console and voice_url and not a.no_request:
        print("All clear: Twilio's real signature for this number will pass. Make one test call now.")
    else:
        print("No problems found in what was checked. Paste the Console's Auth Token and give the Account SID for "
              "the full check.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
