"""Sarvam AI speech-to-text and text-to-speech (used only when SARVAM_API_KEY is set).

Without a key the browser does both, using its built-in speech recognition and voice.
Sarvam speaks and understands all four call languages: hi-IN, od-IN, te-IN, kn-IN.
"""
from __future__ import annotations

import asyncio
import base64
import logging

import httpx

from . import config, metrics, resilience
from .prompts import SPEECH_CODES

log = logging.getLogger("kkr.speech")

TTS_LANG = dict(SPEECH_CODES)  # hi-IN, od-IN, te-IN, kn-IN


class SpeechError(RuntimeError):
    pass


def enabled() -> bool:
    return bool(config.SARVAM_API_KEY)


async def _capped(work, seconds: float, what: str):
    """v1.5.0: the whole Sarvam request (retries included) within `seconds`. A slow or unreachable Sarvam is a
    SpeechError like any other failure, so the caller falls back at once (it used to wait 25 s per attempt, and a
    network error came back as a 500)."""
    dep = "sarvam_stt" if what == "speech-to-text" else "sarvam_tts"  # v1.9.1: each fallback counted (Prometheus)
    breaker = resilience.SARVAM_STT if dep == "sarvam_stt" else resilience.SARVAM_TTS
    if not breaker.allow():  # v1.12.0: Sarvam failed again and again: fall back at once, no timeout to sit out
        work.close()
        metrics.FALLBACKS.inc(dependency=dep, reason="circuit_open")
        raise SpeechError(f"Sarvam {what} is paused after repeated failures")
    try:
        out = await asyncio.wait_for(work, timeout=seconds)
    except SpeechError:
        breaker.failure()
        metrics.FALLBACKS.inc(dependency=dep, reason="error")
        raise
    except (asyncio.TimeoutError, httpx.TimeoutException):
        breaker.failure()
        metrics.FALLBACKS.inc(dependency=dep, reason="timeout")
        raise SpeechError(f"Sarvam {what} took longer than {seconds:g} s") from None
    except httpx.HTTPError as e:
        breaker.failure()
        metrics.FALLBACKS.inc(dependency=dep, reason="unreachable")
        raise SpeechError(f"Sarvam {what} unreachable: {type(e).__name__}") from None
    except ValueError as e:  # a reply that isn't the JSON we expect
        breaker.failure()
        metrics.FALLBACKS.inc(dependency=dep, reason="unreadable")
        raise SpeechError(f"Sarvam {what} sent an unreadable reply: {e}"[:300]) from None
    breaker.success()
    return out


async def transcribe(audio: bytes, filename: str, content_type: str, lang: str, timeout: float | None = None) -> dict:
    """Sarvam is told the call's language: the call is locked to it, so a guess can never switch it (a Hindi
    call that suddenly answered in Odia was a guess). Bhojpuri, Magahi and Maithili go through the Hindi model
    (the read-back catches errors). Gives up after `timeout` seconds (SARVAM_TIMEOUT_SECONDS)."""
    if not enabled():
        raise SpeechError("SARVAM_API_KEY not set")
    seconds = timeout or config.SARVAM_TIMEOUT_SECONDS
    return await _capped(_transcribe(audio, filename, content_type, lang, seconds), seconds, "speech-to-text")


async def _transcribe(audio: bytes, filename: str, content_type: str, lang: str, seconds: float) -> dict:
    language = SPEECH_CODES.get(lang, "hi-IN")
    headers = {"api-subscription-key": config.SARVAM_API_KEY}
    data = {"model": config.SARVAM_STT_MODEL, "mode": config.SARVAM_STT_MODE, "language_code": language}
    async with httpx.AsyncClient(timeout=seconds) as client:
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


_tts_shape: int | None = None  # which request shape below Sarvam accepted last time: tried first from then on


async def synthesize(text: str, lang: str, timeout: float | None = None) -> bytes:
    """Gives up after `timeout` seconds (SARVAM_TIMEOUT_SECONDS; the phone line passes a shorter one)."""
    if not enabled():
        raise SpeechError("SARVAM_API_KEY not set")
    seconds = timeout or config.SARVAM_TIMEOUT_SECONDS
    return await _capped(_synthesize(text, lang, seconds), seconds, "text-to-speech")


async def _synthesize(text: str, lang: str, seconds: float) -> bytes:
    global _tts_shape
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
    order = list(range(len(attempts)))
    if _tts_shape is not None:  # the shape that worked before goes first, so a good key costs one request
        order.remove(_tts_shape)
        order.insert(0, _tts_shape)
    last = None
    async with httpx.AsyncClient(timeout=seconds) as client:
        for i in order:
            body = attempts[i]
            r = await client.post(f"{config.SARVAM_BASE_URL}/text-to-speech", headers=headers, json=body)
            if r.status_code < 400:
                audios = r.json().get("audios") or []
                if audios:
                    _tts_shape = i
                    return base64.b64decode(audios[0])
            last = r
            if r.status_code not in (400, 422):
                break
    raise SpeechError(f"Sarvam TTS {getattr(last, 'status_code', '?')}: {getattr(last, 'text', '')[:300]}")
