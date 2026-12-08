"""Optional LLM field extraction (Sarvam-105B or any OpenAI-compatible chat API).

The LLM only *extracts*; plain code in rules.py validates. Any error or timeout returns
None and the call carries on with the rule-based extractor.
"""
from __future__ import annotations

import json
import logging
import re
from datetime import date

import httpx

from . import config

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
- "job_card": the job card number if said, as two capital letters then digit groups joined by "-", with the family
  number after "/", e.g. "BH-05-002-014-001/245"; null if not said.
- "village": the village name exactly as said; null if not said.
- "start_date": the date work should start as YYYY-MM-DD. Resolve "kal", "agle somvar", "ek tareekh", "1st
  December", "రేపటి నుండి", "ಮುಂದಿನ ಸೋಮವಾರದಿಂದ" against today; if the month is unclear choose the next matching
  date. null if not said.
- "days": integer number of days of work wanted ("chaudah", "fourteen", "పద్నాలుగు", "ಹದಿನಾಲ್ಕು", "14" are all
  14); null if not said.

Never guess, infer or invent a value the caller did not actually say - use null (or [] for names)."""

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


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


def _post(url: str, headers: dict, body: dict) -> dict:
    with httpx.Client(timeout=config.LLM_TIMEOUT_SECONDS) as client:
        r = client.post(url, headers=headers, json=body)
        if r.status_code == 400 and "response_format" in body:
            body = {k: v for k, v in body.items() if k != "response_format"}
            r = client.post(url, headers=headers, json=body)
        r.raise_for_status()
        return r.json()


def extract(text: str, target: str | None, today: date, lang: str) -> dict | None:
    provider = config.llm_provider()
    if not provider or not text:
        return None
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
                          "max_tokens": 400, "reasoning_effort": None})
        else:
            data = _post(f"{config.LLM_BASE_URL.rstrip('/')}/chat/completions",
                         {"Authorization": f"Bearer {config.LLM_API_KEY}"},
                         {"model": config.LLM_MODEL, "messages": messages, "temperature": 0,
                          "response_format": {"type": "json_object"}})
        content = data["choices"][0]["message"].get("content") or ""
        out = _first_json(content)
        if not isinstance(out, dict):
            return None
        return out
    except Exception as e:  # noqa: BLE001
        log.warning("LLM extraction failed, using rules: %s", e)
        return None
