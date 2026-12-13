"""A real phone line: Twilio's voice webhooks drive the same call (dialogue.Call) as the web app.

Off unless TWILIO_AUTH_TOKEN is set. Every webhook must carry Twilio's signature, so nobody else can drive a call.

Inbound:  POST /phone/voice  -> language menu (1 Hindi, 2 Odia, 3 Telugu, 4 Kannada: the languages in
          PHONE_LANGUAGES that can run here, numbered in that order; Odia only when Sarvam can speak it). A number
          for one language skips the menu: set its Voice URL to /phone/voice?lang=te (saves a webhook on a trial).
          -> the consent question inside <Gather input="dtmf speech" language="hi-IN"> (te-IN, kn-IN)
          -> POST /phone/turn?c=<call> with SpeechResult or Digits -> Call.turn() -> next question ... -> <Hangup/>
Keypad:   every yes/no question adds "haan ke liye 1, na ke liye 2"; days, the start date (day and month, 1 4 1 2)
          and the job card's digits (a star between groups) can be typed, ending with #. Names and the village
          need speech; if they can't be understood the call ends as an incomplete receipt and the union calls back.
Telugu, Kannada: like Hindi, with Twilio's Telugu / Kannada voice and speech recognition (or Sarvam's voice with
          PHONE_TTS=sarvam). Not yet tried on a live line.
Odia:     Twilio has no Odia speech recognition or voice, so Odia calls use Sarvam: the prompt is played from
          Sarvam's voice (<Play>), and the answer is a short <Record> that Sarvam transcribes. On a yes/no question,
          1 or 2 ends the recording and counts as the answer. If a number was not understood, the question is asked
          again inside a keypad <Gather> first (keys, then #), with the recording as the fallback.
Proof:    after consent the call is recorded through Twilio's REST API; the recording is stored with the receipt and
          fingerprinted in the record book (seal.py), then deleted from Twilio.
Outbound: a signed-in helper can ask the app to call a worker (the worker asked for a call back; the call starts
          with the same consent question), and can start a check-in call for receipts made on the phone line (the
          number is the caller's own). A check-in stops for good on "ab call mat karo", like on the web.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import logging
import re
import secrets
import threading
import time
from collections import OrderedDict
from urllib.parse import urlsplit, urlunsplit
from xml.sax.saxutils import escape, quoteattr

import httpx

from . import config, speech
from .lang import BY_CODE as _MORE
from .prompts import BCP47, DIGITS, LANGS

log = logging.getLogger("kkr.phone")

API = "https://api.twilio.com/2010-04-01"
YES_NO = {"CONSENT", "READBACK", "FIELD_CONFIRM", "ANYTHING_ELSE", "PAUSE_OFFER", "SHARE", "CALLBACK", "CHECKIN_ASK",
          "GRIEVANCE_OFFER", "DELETE_CONFIRM", "REFUSAL_OFFER", "RETURNING", "RETURNING_NEW"}
STATE_CODE = {"Bihar": "BH", "Jharkhand": "JH", "Odisha": "OR", "Andhra Pradesh": "AP", "Telangana": "TS",
              "Karnataka": "KN"}

# Phone-only lines (the web app shows buttons instead). Kept out of the transcript.
HINTS = {
    "yes_no": {"hi": "हाँ के लिए एक, ना के लिए दो दबाएँ।", "od": "ହଁ ପାଇଁ ଏକ, ନା ପାଇଁ ଦୁଇ ଦବାନ୍ତୁ।"},
    "days": {"hi": "या दिनों की गिनती दबाकर हैश दबाएँ।", "od": "କିମ୍ବା ଦିନ ସଂଖ୍ୟା ଦବାଇ ହ୍ୟାସ୍ ଦବାନ୍ତୁ।"},
    "start_date": {"hi": "या तारीख़ और महीना दबाएँ, जैसे चौदह दिसंबर के लिए एक चार एक दो, फिर हैश।",
                   "od": "କିମ୍ବା ତାରିଖ ଓ ମାସ ଦବାନ୍ତୁ, ଯେପରି ଚଉଦ ଡିସେମ୍ବର ପାଇଁ ଏକ ଚାରି ଏକ ଦୁଇ, ତା'ପରେ ହ୍ୟାସ୍।"},
    "job_card": {"hi": "या जॉब कार्ड के अंक दबाएँ, हर हिस्से के बाद स्टार, आख़िर में हैश।",
                 "od": "କିମ୍ବା ଜବ୍ କାର୍ଡର ଅଙ୍କ ଦବାନ୍ତୁ, ପ୍ରତି ଭାଗ ପରେ ଷ୍ଟାର୍, ଶେଷରେ ହ୍ୟାସ୍।"},
    "menu": {"hi": "नमस्ते। हिंदी के लिए {n} दबाएँ।", "od": "ଓଡ଼ିଆ ପାଇଁ {n} ଦବାନ୍ତୁ।"},  # {n}: its key, as a word
    "gone": {"hi": "यह कॉल ख़त्म हो चुकी है। नमस्ते।", "od": "ଏହି କଲ୍ ଶେଷ ହୋଇସାରିଛି। ନମସ୍କାର।"},
    "busy": {"hi": "माफ़ कीजिए, अभी कुछ गड़बड़ है। थोड़ी देर बाद फिर कॉल करें।",
             "od": "କ୍ଷମା କରିବେ, ଏବେ କିଛି ସମସ୍ୟା ଅଛି। କିଛି ସମୟ ପରେ ପୁଣି କଲ୍ କରନ୍ତୁ।"},
}
for _code, _m in _MORE.items():  # Telugu and Kannada (lang/te.py, lang/kn.py)
    for _k, _v in _m.PHONE.items():
        HINTS[_k][_code] = _v
MENU_FALLBACK = {"hi": "Hindi ke liye {n} dabaiye.", "od": "Odia ke liye {n} dabaiye.",
                 "te": "Telugu ke liye {n} dabaiye.", "kn": "Kannada ke liye {n} dabaiye."}


def enabled() -> bool:
    return bool(config.TWILIO_AUTH_TOKEN)


def can_dial() -> bool:
    """Outbound calls and call recording also need the account SID (REST API) and our number."""
    return enabled() and bool(config.TWILIO_ACCOUNT_SID)


def odia_ok() -> bool:
    """Odia needs Sarvam's voice and speech recognition (Twilio has neither), and the account SID to fetch the
    caller's recorded answer from Twilio."""
    return speech.enabled() and can_dial()


# ---------------------------------------------------------------- free trial or paid account (v1.5.0)
# Twilio's trial accounts (twilio.com/docs/usage/trials/try-out-voice): each step must be answered within 5 s, a
# call is cut off when its action/redirect chain reaches 10 steps, and <Record> is blocked.
_account: dict = {"type": None, "checked": 0.0}
_account_lock = threading.Lock()


def account_type(refresh: bool = False) -> str | None:
    """"Trial" or "Full", from Twilio's API (GET /Accounts/<sid>.json), asked at most every 6 hours. None while
    unknown. Never asked on a call's own time: start-up asks in the background (check_account_soon)."""
    with _account_lock:
        fresh = _account["type"] and time.time() - _account["checked"] < 6 * 3600
        if fresh and not refresh:
            return _account["type"]
    if not can_dial():
        return None
    try:
        r = httpx.get(f"{API}/Accounts/{config.TWILIO_ACCOUNT_SID}.json", auth=_auth(), timeout=6)
        kind = r.json().get("type") if r.status_code == 200 else None
    except (httpx.HTTPError, ValueError) as e:
        log.warning("Could not ask Twilio whether this is a trial account: %s", e)
        kind = None
    if kind:
        with _account_lock:
            _account.update(type=kind, checked=time.time())
        log.info("Twilio account type: %s", kind)
    return kind


def check_account_soon() -> None:
    if config.PHONE_TRIAL == "auto" and can_dial():
        threading.Thread(target=account_type, daemon=True).start()


def is_trial() -> bool:
    """PHONE_TRIAL=true/false says; auto: what Twilio said, and a trial until Twilio has said otherwise (an unknown
    account is treated with the stricter limits, which are safe on a paid one too)."""
    if config.PHONE_TRIAL in ("true", "1", "yes"):
        return True
    if config.PHONE_TRIAL in ("false", "0", "no"):
        return False
    with _account_lock:
        return _account["type"] != "Full"


def step_limit() -> int | None:
    """The step at which a call ends politely (trial accounts only): Twilio itself stops at 10."""
    return max(3, min(config.PHONE_MAX_STEPS, 9)) if is_trial() else None


def lang_ok(lang: str) -> bool:
    """Can a phone call run in this language here? Odia needs <Record>, which a trial account can't use."""
    if lang not in LANGS or lang not in config.PHONE_LANGUAGES:
        return False
    return (odia_ok() and not is_trial()) if lang == "od" else True


def menu_languages() -> list[str]:
    """The languages the caller can choose, in menu order: key 1 is the first, and so on."""
    return [x for x in dict.fromkeys(config.PHONE_LANGUAGES) if lang_ok(x)]


def menu_lines() -> list[tuple[str, str, str]]:
    """'नमस्ते। हिंदी के लिए एक दबाएँ। ଓଡ଼ିଆ ପାଇଁ ଦୁଇ ଦବାନ୍ତୁ। తెలుగు కోసం మూడు నొక్కండి। ...', each in its own language."""
    out = []
    for i, code in enumerate(menu_languages(), start=1):
        out.append((HINTS["menu"][code].format(n=DIGITS[code][i]), code, MENU_FALLBACK[code].format(n=i)))
    return out


def menu_choice(digits: str) -> str | None:
    langs = menu_languages()
    d = (digits or "").strip()[:1]
    return langs[int(d) - 1] if d.isdigit() and 1 <= int(d) <= len(langs) else None


# ---------------------------------------------------------------- Twilio's signature
def signature(token: str, url: str, pairs: list[tuple[str, str]]) -> str:
    """X-Twilio-Signature: base64(HMAC-SHA1(auth token, URL + each POST parameter's name and value, sorted))."""
    params: dict[str, list[str]] = {}
    for k, v in pairs:
        params.setdefault(k, []).append(v)
    s = url + "".join(k + v for k in sorted(params) for v in sorted(set(params[k])))
    return base64.b64encode(hmac.new(token.encode(), s.encode("utf-8"), hashlib.sha1).digest()).decode()


def _port_variants(url: str) -> list[str]:
    """Twilio may sign the URL with or without a port, so check both, as Twilio's own SDKs do (they drop any port,
    or add the scheme's default one)."""
    p = urlsplit(url)
    host = p.hostname or ""
    if ":" in host:
        host = f"[{host}]"
    try:
        port = p.port
    except ValueError:
        return [url]
    port = port or (443 if p.scheme == "https" else 80)
    with_port = urlunsplit((p.scheme, f"{host}:{port}", p.path, p.query, ""))
    without = urlunsplit((p.scheme, host, p.path, p.query, ""))
    return list(dict.fromkeys([url, without, with_port]))


def signature_match(urls: list[str], pairs: list[tuple[str, str]], header: str) -> str | None:
    """Which of `urls` Twilio signed this request for (None: none of them, or no signature). Twilio signs with the
    PRIMARY Auth Token of the account that owns the number: a secondary token or an API key secret never matches,
    however many URLs are tried."""
    if not enabled() or not header:
        return None
    # As bytes: a header with characters outside ASCII is just a wrong signature (comparing str would raise).
    got = header.encode("utf-8", "replace")
    for url in urls:
        for variant in _port_variants(url):
            if hmac.compare_digest(signature(config.TWILIO_AUTH_TOKEN, variant, pairs).encode(), got):
                return url
    return None


def signature_ok(urls: list[str], pairs: list[tuple[str, str]], header: str) -> bool:
    return signature_match(urls, pairs, header) is not None


def token_problem(token: str) -> str | None:
    """Why `token` can't be the Auth Token Twilio signs with (None: it looks right). Twilio Auth Tokens are 32
    characters, 0-9 and a-f. Never repeats the token."""
    t = token or ""
    if not t:
        return None
    if t[0] in "'\"" or t[-1] in "'\"":
        return "it has quote marks around it"
    if any(c.isspace() for c in t):
        return "it has a space or a line break in it"
    if not re.fullmatch(r"[0-9a-fA-F]{32}", t):
        return (f"it is {len(t)} characters long, and Auth Tokens are 32 characters of 0-9 and a-f (an API key "
                f"secret, or a test script's placeholder, is not the Auth Token)")
    return None


# ---------------------------------------------------------------- the keypad
def keypad_text(state: str, pending: str | None, digits: str, default_state: str | None) -> str | None:
    """What a key press means in this state, as words the NLU already understands (Latin script, so a key
    press never switches the call's language)."""
    d = (digits or "").strip()
    if not d or d == "hangup":
        return None
    numeric = "days" if state == "CHECKIN_DAYS" else (pending if state == "ASK" else None)
    if numeric == "days":
        n = d.rstrip("#").replace("*", "")
        return f"{int(n)} din" if n.isdigit() else None
    if numeric == "start_date":
        n = d.rstrip("#").replace("*", "")
        if n.isdigit() and len(n) in (3, 4):
            return f"{int(n[:-2])}/{int(n[-2:])}"
        return f"{int(n)} tareekh" if n.isdigit() and len(n) <= 2 else None
    if numeric == "job_card":
        groups = [g for g in d.rstrip("#").split("*") if g]
        if len(groups) < 4 or not all(g.isdigit() for g in groups):
            return None
        code = STATE_CODE.get(default_state or "", "BH")
        return f"{code} {' '.join(groups[:-1])} / {groups[-1]}"
    if state in YES_NO or state == "CHECKIN_ASK":
        return {"1": "haan", "2": "nahi"}.get(d[0])
    return None


NUMBER_HINTS = ("days", "start_date", "job_card")


def hint_for(state: str, pending: str | None) -> str | None:
    if state in YES_NO:
        return "yes_no"
    if state == "CHECKIN_DAYS" or (state == "ASK" and pending == "days"):
        return "days"
    if state == "ASK" and pending in ("start_date", "job_card"):
        return pending
    return None


# ---------------------------------------------------------------- what Twilio plays
AUDIO_SECONDS = 15 * 60  # Twilio fetches a <Play> file within moments; a read-back can hold a name, so not for long
_audio: "OrderedDict[str, tuple[float, bytes]]" = OrderedDict()  # unguessable token -> (made at, Sarvam audio)
_audio_lock = threading.Lock()


def remember_audio(data: bytes) -> str:
    token = secrets.token_urlsafe(18)
    with _audio_lock:
        _audio[token] = (time.time(), data)
        while len(_audio) > 400:
            _audio.popitem(last=False)
    return token


def audio_for(token: str) -> bytes | None:
    with _audio_lock:
        item = _audio.get(token)
    if not item or time.time() - item[0] > AUDIO_SECONDS:
        return None
    return item[1]


VOICES = {"hi": lambda: config.PHONE_VOICE, "te": lambda: config.PHONE_VOICE_TE, "kn": lambda: config.PHONE_VOICE_KN}


def say(text: str, lang: str = "hi") -> str:
    """Twilio's own voice: Hindi, Telugu or Kannada. Odia has none (see speak_all): Odia's Latin-script fallback is
    read by the Hindi voice."""
    lang = lang if lang in VOICES else "hi"
    return f'<Say language="{BCP47[lang]}" voice={quoteattr(VOICES[lang]())}>{escape(text)}</Say>'


async def speak_all(lines: list[tuple[str, str, str]], base: str) -> str:
    """lines: (text to speak, its language, a Latin-script fallback). Hindi, Telugu and Kannada use Twilio's voice
    unless PHONE_TTS is "sarvam"; Odia always uses Sarvam. If Sarvam fails or takes longer than
    PHONE_SARVAM_TIMEOUT_SECONDS (Twilio waits 5 s for each step of a trial call), Twilio's voice reads the text
    (Odia: its Latin-script fallback, in the Hindi voice)."""
    import asyncio

    async def one(text: str, lang: str, fallback: str) -> str:
        if lang == "od" or config.PHONE_TTS == "sarvam":
            if speech.enabled():
                try:
                    token = remember_audio(await speech.synthesize(text, lang,
                                                                   timeout=config.PHONE_SARVAM_TIMEOUT_SECONDS))
                    return f"<Play>{escape(base)}/phone/audio/{token}.wav</Play>"
                except speech.SpeechError as e:
                    log.warning("Phone TTS: %s", e)
            if lang == "od":
                return say(fallback or text)
        return say(text, lang)

    parts = await asyncio.gather(*(one(*x) for x in lines if x[0]))
    return "".join(parts)


def listen(inner: str, action: str, lang: str, yes_no: bool, keys_first: bool = False) -> str:
    """How the next answer is heard, with the question (`inner`) played first.
    Hindi, Telugu, Kannada: Twilio's own speech recognition and the keypad at once, in one <Gather>. Silence still calls us
    (actionOnEmptyResult), so the call can ask again or end the way the web app does.
    Odia: Twilio cannot recognise Odia, so the answer is a short <Record> that Sarvam transcribes. On a yes/no
    question 1 or 2 ends the recording and is the answer. `keys_first` (a number that was not understood once):
    the question plays inside a keypad <Gather>; if no key is pressed, the recording takes over. Twilio's docs don't
    say whether a silent <Record> calls us, so a <Redirect> after it counts as silence either way."""
    one_key = ' numDigits="1"' if yes_no else ""
    if lang != "od":
        timeout = "auto" if yes_no else "2"  # names and dates come with pauses: wait 2 s before deciding it's over
        return (f'<Gather input="dtmf speech" language="{BCP47.get(lang, "hi-IN")}" action={quoteattr(action)} '
                f'method="POST" '
                f'speechTimeout="{timeout}" timeout="6" finishOnKey="#" actionOnEmptyResult="true"{one_key}>'
                f'{inner}</Gather>')
    finish = "12#" if yes_no else "#"
    record = (f'<Record action={quoteattr(action + "&rec=1")} method="POST" maxLength="20" timeout="3" '
              f'playBeep="false" trim="trim-silence" finishOnKey="{finish}"/>'
              f'<Redirect method="POST">{escape(action + "&silent=1")}</Redirect>')
    if keys_first:
        return (f'<Gather input="dtmf" action={quoteattr(action)} method="POST" timeout="6" finishOnKey="#">'
                f'{inner}</Gather>{record}')
    return inner + record


def response(body: str) -> str:
    return f'<?xml version="1.0" encoding="UTF-8"?><Response>{body}</Response>'


# ---------------------------------------------------------------- Twilio's REST API (recordings, outbound calls)
def _auth() -> tuple[str, str]:
    return config.TWILIO_ACCOUNT_SID, config.TWILIO_AUTH_TOKEN


def twilio_url(url: str) -> bool:
    """Only ever fetch from or delete on Twilio's own API (never a URL someone else chose)."""
    return bool(re.fullmatch(r"https://api\.twilio\.com/2010-04-01/Accounts/AC[0-9a-fA-F]{32}/Recordings/RE[0-9a-fA-F]{32}",
                             url or ""))


def fetch_recording(url: str, ext: str = "wav", tries: int = 1, wait: float = 0.5, timeout: float = 20) -> bytes:
    """Twilio's docs: a <Record> answer's file "may not yet be accessible when the action callback is sent", so a
    404 is tried again a few times (the caller is waiting on the line, so not for long: `timeout` per try)."""
    if not twilio_url(url):
        raise ValueError("not a Twilio recording URL")
    for i in range(max(1, tries)):
        r = httpx.get(f"{url}.{ext}", auth=_auth(), timeout=timeout, follow_redirects=True)
        if r.status_code != 404 or i == tries - 1:
            break
        time.sleep(wait)
    r.raise_for_status()
    return r.content


def delete_recording(url: str) -> None:
    """Twilio keeps recordings until deleted: once we have the copy (or it isn't needed), delete theirs."""
    if not twilio_url(url):
        return
    try:
        httpx.delete(f"{url}.json", auth=_auth(), timeout=15)
    except httpx.HTTPError as e:
        log.warning("Could not delete a Twilio recording: %s", e)


def start_recording(call_sid: str, callback: str) -> None:
    """Record the rest of the call (after the caller said yes to the consent question)."""
    try:
        r = httpx.post(f"{API}/Accounts/{config.TWILIO_ACCOUNT_SID}/Calls/{call_sid}/Recordings.json", auth=_auth(),
                       data={"RecordingStatusCallback": callback, "RecordingStatusCallbackEvent": "completed",
                             # both sides, mixed: the caller (inbound) and what the call plays, <Say>/<Play>
                             # (outbound). "both" is Twilio's default; v1.7.0 says it so the agent stays in it.
                             "RecordingChannels": "mono", "RecordingTrack": "both"}, timeout=15)
        if r.status_code >= 400:
            log.warning("Twilio did not start the recording: %s %s", r.status_code, r.text[:200])
    except httpx.HTTPError as e:
        log.warning("Twilio did not start the recording: %s", e)


def dial(to: str, answer_url: str, status_url: str) -> str:
    """An outbound call; Twilio fetches answer_url when it is picked up. Returns the call's SID."""
    r = httpx.post(f"{API}/Accounts/{config.TWILIO_ACCOUNT_SID}/Calls.json", auth=_auth(), timeout=20,
                   data={"To": to, "From": config.TWILIO_NUMBER, "Url": answer_url, "Method": "POST",
                         "StatusCallback": status_url, "StatusCallbackMethod": "POST"})
    if r.status_code >= 400:
        raise RuntimeError(f"Twilio {r.status_code}: {r.text[:200]}")
    return r.json().get("sid", "")


def e164(phone: str) -> str | None:
    """'+91 98765 43210', '098765 43210' or '98765-43210' -> '+919876543210' (Indian mobile numbers only)."""
    digits = re.sub(r"\D", "", phone or "")
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    return f"+91{digits}" if re.fullmatch(r"[6-9]\d{9}", digits) else None


def pretty(phone: str) -> str:
    """'+919876543210' -> '+91 98765 43210', the way the app shows numbers."""
    n = e164(phone)
    return f"+91 {n[3:8]} {n[8:]}" if n else (phone or "")[:20]
