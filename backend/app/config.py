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
SARVAM_STT_AUTODETECT = _env("SARVAM_STT_AUTODETECT", "true").lower() in ("1", "true", "yes")
SARVAM_TTS_MODEL = _env("SARVAM_TTS_MODEL", "bulbul:v3")
SARVAM_TTS_SPEAKER = _env("SARVAM_TTS_SPEAKER", "priya")
SARVAM_LLM_MODEL = _env("SARVAM_LLM_MODEL", "sarvam-105b")

# Any OpenAI-compatible chat API (optional) for field extraction.
LLM_PROVIDER = _env("LLM_PROVIDER", "auto").lower()   # auto | sarvam | openai | none
LLM_API_KEY = _env("LLM_API_KEY")
LLM_BASE_URL = _env("LLM_BASE_URL", "https://api.openai.com/v1")
LLM_MODEL = _env("LLM_MODEL")
LLM_TIMEOUT_SECONDS = float(_env("LLM_TIMEOUT_SECONDS", "8") or 8)

SEED_SAMPLE_DATA = _env("SEED_SAMPLE_DATA", "false").lower() in ("1", "true", "yes")


def llm_provider() -> str | None:
    if LLM_PROVIDER == "none":
        return None
    if LLM_PROVIDER == "openai" or (LLM_PROVIDER == "auto" and LLM_API_KEY):
        return "openai" if (LLM_API_KEY and LLM_MODEL) else None
    if LLM_PROVIDER in ("sarvam", "auto") and SARVAM_API_KEY:
        return "sarvam"
    return None
