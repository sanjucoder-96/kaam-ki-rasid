"""Sarvam AI speech-to-text and text-to-speech (used only when SARVAM_API_KEY is set).

Without a key the browser does both, using its built-in speech recognition and voice.
Sarvam speaks and understands all four call languages: hi-IN, od-IN, te-IN, kn-IN.
"""
from __future__ import annotations

import base64
import logging

import httpx

from . import config
from .prompts import SPEECH_CODES

log = logging.getLogger("kkr.speech")

TTS_LANG = dict(SPEECH_CODES)  # hi-IN, od-IN, te-IN, kn-IN


class SpeechError(RuntimeError):
    pass


def enabled() -> bool:
    return bool(config.SARVAM_API_KEY)


async def transcribe(audio: bytes, filename: str, content_type: str, lang: str) -> dict:
    """Sarvam is told the call's language: the call is locked to it, so a guess can never switch it (a Hindi
    call that suddenly answered in Odia was a guess). Bhojpuri, Magahi and Maithili go through the Hindi model
    (the read-back catches errors)."""
    if not enabled():
        raise SpeechError("SARVAM_API_KEY not set")
    language = SPEECH_CODES.get(lang, "hi-IN")
    headers = {"api-subscription-key": config.SARVAM_API_KEY}
    data = {"model": config.SARVAM_STT_MODEL, "mode": config.SARVAM_STT_MODE, "language_code": language}
    async with httpx.AsyncClient(timeout=25) as client:
        r = await client.post(f"{config.SARVAM_BASE_URL}/speech-to-text", headers=headers, data=data,
                              files={"file": (filename, audio, content_type or "audio/wav")})
        if r.status_code == 400 and "mode" in r.text:
            data.pop("mode", None)
            r = await client.post(f"{config.SARVAM_BASE_URL}/speech-to-text", headers=headers, data=data,
                                  files={"file": (filename, audio, content_type or "audio/wav")})
    if r.status_code >= 400:
        raise SpeechError(f"Sarvam STT {r.status_code}: {r.text[:300]}")
    j = r.json()
    return {"transcript": j.get("transcript") or "", "language_code": j.get("language_code"),
            "language_probability": j.get("language_probability")}


async def synthesize(text: str, lang: str) -> bytes:
    if not enabled():
        raise SpeechError("SARVAM_API_KEY not set")
    headers = {"api-subscription-key": config.SARVAM_API_KEY}
    base = {"text": text[:2500], "model": config.SARVAM_TTS_MODEL, "speaker": config.SARVAM_TTS_SPEAKER,
            "pace": 0.95, "speech_sample_rate": 22050}
    code = TTS_LANG.get(lang, "hi-IN")
    # The REST field has been called both language_code and target_language_code; try both,
    # then fall back to the model's default speaker if ours is not valid for that model.
    attempts = [
        {**base, "language_code": code},
        {**base, "target_language_code": code},
        {**{k: v for k, v in base.items() if k != "speaker"}, "language_code": code},
        {**{k: v for k, v in base.items() if k != "speaker"}, "target_language_code": code},
    ]
    last = None
    async with httpx.AsyncClient(timeout=25) as client:
        for body in attempts:
            r = await client.post(f"{config.SARVAM_BASE_URL}/text-to-speech", headers=headers, json=body)
            if r.status_code < 400:
                audios = r.json().get("audios") or []
                if audios:
                    return base64.b64decode(audios[0])
            last = r
            if r.status_code not in (400, 422):
                break
    raise SpeechError(f"Sarvam TTS {getattr(last, 'status_code', '?')}: {getattr(last, 'text', '')[:300]}")
