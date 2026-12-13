"""Optional LLM field extraction (Sarvam-105B or any OpenAI-compatible chat API).

The LLM only *extracts*; plain code in rules.py validates. Any error or timeout returns
None and the call carries on with the rule-based extractor.
"""
from __future__ import annotations

import json
import logging
import re
import threading
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout
from datetime import date

import httpx

from . import config, metrics, resilience

log = logging.getLogger("kkr.llm")

SYSTEM = """You extract fields from ONE utterance by a caller in a phone call. The caller is a rural worker in
India asking for job-guarantee (rozgar guarantee, upadhi hami) work. They may speak Hindi, Bhojpuri, Magahi,
Maithili, Odia, Telugu, Kannada or Hinglish, written in Devanagari, Odia, Telugu, Kannada or Latin script, and may
mix English words such as "job card" or "December".

Today is {today} ({weekday}). The agent just asked about: {target}.

Return ONLY a JSON object with exactly these keys:
- "names": list of {{"name": <name exactly as said, same script, without case endings such as "-కు" or "-ಗೆ">,
  "rel": <Hindi relation word such as "पत्नी", "बेटा" (also for Telugu "భార్య" or Kannada "ಹೆಂಡತಿ"), or null for
  the caller>}} for the people who need work; [] if no names were said.
- "village": the village name exactly as said; null if not said.
- "start_date": the date work should start as YYYY-MM-DD. Resolve "kal", "agle somvar", "ek tareekh", "1st
  December", "రేపటి నుండి", "ಮುಂದಿನ ಸೋಮವಾರದಿಂದ" against today; if the month is unclear choose the next matching
  date. null if not said.
- "days": integer number of days of work wanted ("chaudah", "fourteen", "పద్నాలుగు", "ಹದಿನಾಲ್ಕು", "14" are all
  14); null if not said.

Extract only the CURRENT work request. Ignore past jobs, unrelated conversation and superseded quantities: for
"last time N days ... this time M days" the requested duration is M. A number that is part of a date ("15 जनवरी",
"15th January") is never the number of days.
Never return job-card identifiers. Never guess missing or ambiguous details; use null or []."""

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
# v1.5.0: the LLM answers within a hard time limit (the whole answer, retries included). A late answer is
# dropped and the rules carry on; its request finishes in the background on one of these threads.
_pool = ThreadPoolExecutor(max_workers=config.LLM_MAX_INFLIGHT, thread_name_prefix="kkr-llm")
# v1.14.0: a bulkhead. Found by tools/chaos_test.py (llm_outage): while the LLM hung, turns queued behind the hanging
# requests and each waited out the whole timeout until the breaker had counted 3 failures. Now a turn that finds every
# slot taken goes to the rules at once; a slot is freed when its request ends (the HTTP timeout bounds that).
_slots = threading.BoundedSemaphore(config.LLM_MAX_INFLIGHT)


def _first_json(text: str) -> dict | None:
    if not text:
        return None
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    start = text.find("{")
    while start != -1:
        depth = 0
        for i in range(start, len(text)):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(text[start:i + 1])
                    except json.JSONDecodeError:
                        break
        start = text.find("{", start + 1)
    return None


def _post(url: str, headers: dict, body: dict, seconds: float) -> dict:
    with httpx.Client(timeout=seconds) as client:
        r = client.post(url, headers=headers, json=body)
        if r.status_code == 400 and "response_format" in body:
            body = {k: v for k, v in body.items() if k != "response_format"}
            r = client.post(url, headers=headers, json=body)
        r.raise_for_status()
        return r.json()


def extract(text: str, target: str | None, today: date, lang: str, timeout: float | None = None,
            channel: str = "web") -> dict | None:
    """The LLM's reading of one answer, or None if it has none within `timeout` seconds (LLM_TIMEOUT_SECONDS; on a
    phone call PHONE_LLM_TIMEOUT_SECONDS, as Twilio waits only 5 s for each step of a trial call)."""
    provider = config.llm_provider()
    if not provider or not text:
        return None
    seconds = timeout or (config.PHONE_LLM_TIMEOUT_SECONDS if channel == "phone" else config.LLM_TIMEOUT_SECONDS)
    if not resilience.LLM.allow():  # v1.12.0: the LLM failed again and again: rules at once, no timeout to sit out
        metrics.FALLBACKS.inc(dependency="llm", reason="circuit_open")
        return None
    if not _slots.acquire(blocking=False):
        metrics.FALLBACKS.inc(dependency="llm", reason="busy")
        return None
    try:
        job = _pool.submit(_extract, provider, text, target, today, seconds)
    except Exception:  # noqa: BLE001 - e.g. the pool is shutting down: the rules answer
        _slots.release()
        return None
    job.add_done_callback(lambda _done: _slots.release())
    try:
        out = job.result(timeout=seconds)
    except FutureTimeout:
        resilience.LLM.failure()
        metrics.FALLBACKS.inc(dependency="llm", reason="timeout")
        log.warning("LLM extraction took longer than %g s, using rules", seconds)
        return None
    except Exception as e:  # noqa: BLE001
        resilience.LLM.failure()
        metrics.FALLBACKS.inc(dependency="llm", reason="error")
        log.warning("LLM extraction failed, using rules: %s", e)
        return None
    if out is None:  # an error, or no usable JSON: the rules carry on (counted for Prometheus)
        metrics.FALLBACKS.inc(dependency="llm", reason="no_answer")
    return out


def _extract(provider: str, text: str, target: str | None, today: date, seconds: float) -> dict | None:
    messages = [
        {"role": "system", "content": SYSTEM.format(today=today.isoformat(), weekday=WEEKDAYS[today.weekday()],
                                                    target=target or "name, job card, village, start date, days")},
        {"role": "user", "content": text},
    ]
    try:
        if provider == "sarvam":
            data = _post(f"{config.SARVAM_BASE_URL}/v1/chat/completions",
                         {"api-subscription-key": config.SARVAM_API_KEY,
                          "Authorization": f"Bearer {config.SARVAM_API_KEY}"},
                         {"model": config.SARVAM_LLM_MODEL, "messages": messages, "temperature": 0.1,
                          "max_tokens": 400, "reasoning_effort": None}, seconds)
        else:
            data = _post(f"{config.LLM_BASE_URL.rstrip('/')}/chat/completions",
                         {"Authorization": f"Bearer {config.LLM_API_KEY}"},
                         {"model": config.LLM_MODEL, "messages": messages, "temperature": 0,
                          "response_format": {"type": "json_object"}}, seconds)
        resilience.LLM.success()  # the service answered (a reply without JSON is not an outage)
        content = data["choices"][0]["message"].get("content") or ""
        out = _first_json(content)
        if not isinstance(out, dict):
            return None
        return out
    except Exception as e:  # noqa: BLE001
        # HTTP errors and 429s: the service failed (a timeout is counted once, by extract())
        if not isinstance(e, (KeyError, IndexError, TypeError, httpx.TimeoutException)):
            resilience.LLM.failure()
        log.warning("LLM extraction failed, using rules: %s", e)
        return None
