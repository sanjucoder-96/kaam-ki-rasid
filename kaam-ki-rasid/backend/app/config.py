"""Configuration from environment variables. Nothing here is required: with no keys the
app runs fully on the browser's speech engine and the rule-based extractor."""
from __future__ import annotations

import os
from pathlib import Path


def _env(name: str, default: str = "") -> str:
    return (os.getenv(name) or default).strip()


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

# Any OpenAI-compatible chat API (optional) for field extraction.
LLM_PROVIDER = _env("LLM_PROVIDER", "auto").lower()   # auto | sarvam | openai | none
LLM_API_KEY = _env("LLM_API_KEY")
LLM_BASE_URL = _env("LLM_BASE_URL", "https://api.openai.com/v1")
LLM_MODEL = _env("LLM_MODEL")
LLM_TIMEOUT_SECONDS = float(_env("LLM_TIMEOUT_SECONDS", "8") or 8)

# Optional helper PIN. When set, the web app (dashboard, call screen, files, settings) asks for it
# before showing anything. Left empty, the app is open, as in the round-2 prototype.
HELPER_PIN = _env("HELPER_PIN")

SEED_SAMPLE_DATA = _env("SEED_SAMPLE_DATA", "false").lower() in ("1", "true", "yes")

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


def llm_provider() -> str | None:
    if LLM_PROVIDER == "none":
        return None
    if LLM_PROVIDER == "openai" or (LLM_PROVIDER == "auto" and LLM_API_KEY):
        return "openai" if (LLM_API_KEY and LLM_MODEL) else None
    if LLM_PROVIDER in ("sarvam", "auto") and SARVAM_API_KEY:
        return "sarvam"
    return None
