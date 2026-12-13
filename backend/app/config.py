"""Configuration from environment variables. Nothing here is required: with no keys the
app runs fully on the browser's speech engine and the rule-based extractor."""
from __future__ import annotations

import os
from pathlib import Path


def _env(name: str, default: str = "") -> str:
    return (os.getenv(name) or default).strip()


def _num(name: str, default: float) -> float:
    """A number from the environment; a typo falls back to the default instead of stopping the app."""
    try:
        v = float(_env(name) or default)
    except ValueError:
        return default
    return v if v > 0 else default


DATA_DIR = Path(_env("DATA_DIR", str(Path(__file__).resolve().parents[2] / "data"))).resolve()
FRONTEND_DIR = Path(_env("FRONTEND_DIR", str(Path(__file__).resolve().parents[2] / "frontend"))).resolve()
TIMEZONE = _env("TIMEZONE", "Asia/Kolkata")
DEMO_TODAY = _env("DEMO_TODAY")  # optional YYYY-MM-DD: freeze "today" for a demo recording

# Sarvam AI (optional): speech-to-text, text-to-speech and the extraction LLM.
SARVAM_API_KEY = _env("SARVAM_API_KEY")
SARVAM_BASE_URL = _env("SARVAM_BASE_URL", "https://api.sarvam.ai")
SARVAM_STT_MODEL = _env("SARVAM_STT_MODEL", "saaras:v4")
SARVAM_STT_MODE = _env("SARVAM_STT_MODE", "transcribe")
# (SARVAM_STT_AUTODETECT is gone in 1.4.0: speech is always transcribed in the call's language.)
SARVAM_TTS_MODEL = _env("SARVAM_TTS_MODEL", "bulbul:v3")
SARVAM_TTS_SPEAKER = _env("SARVAM_TTS_SPEAKER", "priya")
SARVAM_LLM_MODEL = _env("SARVAM_LLM_MODEL", "sarvam-105b")
# v1.5.0: Sarvam speech never holds a call up. Past this many seconds the browser uses its own voice / recogniser
# (one slow answer on stage used to mean 25 s of silence).
SARVAM_TIMEOUT_SECONDS = _num("SARVAM_TIMEOUT_SECONDS", 6)

# Any OpenAI-compatible chat API (optional) for field extraction.
LLM_PROVIDER = _env("LLM_PROVIDER", "auto").lower()   # auto | sarvam | openai | none
LLM_API_KEY = _env("LLM_API_KEY")
LLM_BASE_URL = _env("LLM_BASE_URL", "https://api.openai.com/v1")
LLM_MODEL = _env("LLM_MODEL")
LLM_TIMEOUT_SECONDS = _num("LLM_TIMEOUT_SECONDS", 8)  # the whole LLM answer, retries included (web app)
LLM_MAX_INFLIGHT = max(1, int(_num("LLM_MAX_INFLIGHT", 4)))  # v1.14.0: LLM requests at once per process; more go to the rules
# v1.15.0: how long a copy of a call loaded from Redis that is older than what the caller's side has seen answers
# "try again" (the newest copy is being written back by the instance that served the call while Redis was away),
# before this copy is used anyway, so a call is never stuck if that instance died first
STALE_COPY_WAIT_SECONDS = max(0.0, _num("STALE_COPY_WAIT_SECONDS", 10))

# Optional helper PIN. When set, the web app (dashboard, call screen, files, settings) asks for it
# before showing anything. Left empty (v1.5.0), only this computer and the local network can use it: a visitor
# who comes through a tunnel or proxy gets a locked page. Receipt check pages and the phone line stay open.
HELPER_PIN = _env("HELPER_PIN")

SEED_SAMPLE_DATA = _env("SEED_SAMPLE_DATA", "false").lower() in ("1", "true", "yes")

# v1.9.1: scale-out backends, all optional (pip install -r requirements-scale.txt). Empty = the single-box defaults.
DATABASE_URL = _env("DATABASE_URL")   # postgresql://user:pass@host:5432/kkr -> PostgreSQL instead of the SQLite file
REDIS_URL = _env("REDIS_URL")         # redis://host:6379/0 -> sign-in state (PIN lockout, sign-outs) shared by every instance
# Where background jobs (Twilio recording start/delete) run: "thread" (in the app, the default) or "rq" (an RQ worker,
# needs REDIS_URL and a running `rq worker kkr`). Kept separate from REDIS_URL so Redis alone never strands a job.
BACKGROUND_JOBS = _env("BACKGROUND_JOBS", "thread").lower()

# v1.11.0: where calls in progress live. "memory" (default): this process. "redis" (needs REDIS_URL): Redis, shared by
# every instance and kept across restarts. Calls are never pushed out to make room: a full table refuses NEW calls.
CALL_STATE = _env("CALL_STATE", "memory").lower()
# v1.12.0: when a receipt's application PDF and preview image are drawn (about 0.4 s of CPU each).
# "inline" (default): during the call's receipt turn, as before. "lazy": on first download, then kept. "background":
# queued right after the receipt is sealed (BACKGROUND_JOBS decides thread or RQ), drawn on download if not done yet.
# The receipt itself (record + record-book line) is always saved first, inside the call.
PDF_MODE = (_env("PDF_MODE", "inline") or "inline").lower()
# v1.12.0: circuit breakers for the LLM and Sarvam: after this many failures in a row, skip the service for the cool-down
# (the call uses its fallback at once instead of waiting out a timeout on every turn). 0 turns the breakers off.
CIRCUIT_FAILURES = int(_env("CIRCUIT_FAILURES", "3") or 3)
CIRCUIT_COOLDOWN_SECONDS = float(_env("CIRCUIT_COOLDOWN_SECONDS", "30") or 30)
MAX_LIVE_CALLS = int(_env("MAX_LIVE_CALLS", "5000") or 5000)              # per instance
CALL_TTL_SECONDS = int(_env("CALL_TTL_SECONDS", "7200") or 7200)         # a silent call is dropped after this
ENDED_CALL_TTL_SECONDS = int(_env("ENDED_CALL_TTL_SECONDS", "1800") or 1800)  # an ended call stays this long

# v1.10.0: which carrier places outgoing calls: "twilio" (default, the full voice line) or "exotel" (Indian numbers;
# rings the worker into an Exotel call flow). See app/telephony.py and docs/SCALING.md.
TELEPHONY_PROVIDER = _env("TELEPHONY_PROVIDER", "twilio").lower()
EXOTEL_SID = _env("EXOTEL_SID")              # account SID (Exotel dashboard > API settings)
EXOTEL_API_KEY = _env("EXOTEL_API_KEY")
EXOTEL_API_TOKEN = _env("EXOTEL_API_TOKEN")
EXOTEL_CALLER_ID = _env("EXOTEL_CALLER_ID")  # your ExoPhone (Indian virtual number)
EXOTEL_APP_ID = _env("EXOTEL_APP_ID")        # the call flow to run (App Bazaar > My Apps)
EXOTEL_HOST = _env("EXOTEL_HOST", "api.exotel.com")

# v1.9.1: who may read the Prometheus metrics at /metrics. Set: requests with "Authorization: Bearer <token>".
# Empty: this computer and its local network only (a Prometheus container next to the app is on that network).
METRICS_TOKEN = _env("METRICS_TOKEN")

# Where phones can reach this app (e.g. https://kkr.example.org): the QR code on each receipt opens
# <PUBLIC_URL>/v/<receipt>. Can also be set in the app (Settings). Empty: the address the helper used.
PUBLIC_URL = _env("PUBLIC_URL").rstrip("/")

# The "simulate tampering" button for demos. Set DEMO_TOOLS=false for real use.
DEMO_TOOLS = _env("DEMO_TOOLS", "true").lower() in ("1", "true", "yes")

# A real phone line through Twilio (optional, see README "Phone line"). Off unless TWILIO_AUTH_TOKEN is set.
TWILIO_ACCOUNT_SID = _env("TWILIO_ACCOUNT_SID")   # for recordings and check-in calls (Twilio's REST API)
TWILIO_AUTH_TOKEN = _env("TWILIO_AUTH_TOKEN")     # checks every webhook's signature
TWILIO_NUMBER = _env("TWILIO_NUMBER")             # our number in +E.164, shown to people we call back
PHONE_VOICE = _env("PHONE_VOICE", "Google.hi-IN-Neural2-A")  # Twilio's Hindi voice
PHONE_VOICE_TE = _env("PHONE_VOICE_TE", "Google.te-IN-Standard-A")  # Twilio's Telugu voice
PHONE_VOICE_KN = _env("PHONE_VOICE_KN", "Google.kn-IN-Standard-A")  # Twilio's Kannada voice
PHONE_TTS = _env("PHONE_TTS", "twilio").lower()   # twilio | sarvam, for Hindi, Telugu, Kannada; Odia always uses Sarvam
PHONE_RECORD = _env("PHONE_RECORD", "true").lower() in ("1", "true", "yes")  # record after consent, as proof
# Languages offered on the phone line, in menu order ("press 1 for Hindi, 2 for Odia ..."). Odia is offered only
# when Sarvam and the account SID are set (it needs a recording); a language left out is never offered.
PHONE_LANGUAGES = [x.strip() for x in _env("PHONE_LANGUAGES", "hi,od,te,kn").split(",") if x.strip()]
# v1.5.0: Twilio waits 5 s for each step of a trial call (15 s on a paid account), so on the phone the LLM gets
# 2 s and Sarvam's voice 2.5 s; past that the rules / Twilio's own voice carry on.
PHONE_LLM_TIMEOUT_SECONDS = _num("PHONE_LLM_TIMEOUT_SECONDS", 2)
PHONE_SARVAM_TIMEOUT_SECONDS = _num("PHONE_SARVAM_TIMEOUT_SECONDS", 2.5)
# Is the Twilio account a free trial? auto: asked from Twilio's API at start-up (until known, treated as a trial).
# A trial call is cut off by Twilio at its 10th step and can't <Record>, so the call ends politely by step
# PHONE_MAX_STEPS with its receipt number read out, and Odia (which needs <Record>) is not offered.
PHONE_TRIAL = _env("PHONE_TRIAL", "auto").lower()   # auto | true | false
PHONE_TRIAL_KEY_SHA256 = _env("PHONE_TRIAL_KEY_SHA256")  # optional independent credential for the trial console
PHONE_MAX_STEPS = int(_num("PHONE_MAX_STEPS", 8))


def llm_provider() -> str | None:
    if LLM_PROVIDER == "none":
        return None
    if LLM_PROVIDER == "openai" or (LLM_PROVIDER == "auto" and LLM_API_KEY):
        return "openai" if (LLM_API_KEY and LLM_MODEL) else None
    if LLM_PROVIDER in ("sarvam", "auto") and SARVAM_API_KEY:
        return "sarvam"
    return None
