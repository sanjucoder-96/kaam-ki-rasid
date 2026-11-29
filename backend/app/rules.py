"""Plain-code validation and deadline rules (the LLM, when used, only extracts)."""
from __future__ import annotations

import re
from datetime import date, timedelta

from .nlu.lexicon import STATE_CODES

JOB_CARD_RE = re.compile(r"^[A-Z]{2}(-\d{1,6}){1,6}(/\d{1,6})?$")
MAX_DAYS = 125          # days of work guaranteed per household per year
START_WINDOW_DAYS = 60  # start date must be within the next 60 days
WORK_DUE_DAYS = 15      # work is due within 15 days of the request

DEFAULT_SETTINGS = {
    "default_state": "Bihar",
    "caller_id": "+91 90000 00001",
    "helpline": "1800 000 0000",
    "union": {"name": "Gram Mazdoor Sangathan (sample)", "phone": "1800 123 0000"},
    "block_office": {"name": "Block Programme Office (sample)", "phone": "1800 456 0000"},
    "pause_windows": {
        "Bihar": [
            {"from": "07-01", "to": "07-31", "label": "Paddy transplanting — SAMPLE dates, not official"},
            {"from": "12-15", "to": "01-05", "label": "Rabi sowing — SAMPLE dates, not official"},
        ],
        "Jharkhand": [
            {"from": "07-05", "to": "07-31", "label": "Paddy transplanting — SAMPLE dates, not official"},
            {"from": "12-20", "to": "01-10", "label": "Rabi sowing — SAMPLE dates, not official"},
        ],
        "Odisha": [
            {"from": "06-25", "to": "07-20", "label": "Kharif sowing — SAMPLE dates, not official"},
            {"from": "12-10", "to": "12-31", "label": "Kharif harvest — SAMPLE dates, not official"},
        ],
    },
}


def valid_job_card(jc: str | None) -> bool:
    if not jc or not JOB_CARD_RE.match(jc):
        return False
    digit_groups = re.findall(r"\d+", jc)
    return len(digit_groups) >= 3


def check_days(n: int | None) -> str | None:
    if n is None or not (1 <= n <= MAX_DAYS):
        return "days_range"
    return None


def check_start(d: date | None, today: date) -> str | None:
    if d is None:
        return "date_past"
    delta = (d - today).days
    if delta < 0:
        return "date_past"
    if delta > START_WINDOW_DAYS:
        return "date_far"
    return None


def due_date(recorded: date, start: date) -> date:
    """Work is due by the later of (request date + 15 days) and the requested start date."""
    return max(recorded + timedelta(days=WORK_DUE_DAYS), start)


def state_from_job_card(jc: str | None) -> str | None:
    if not jc:
        return None
    return STATE_CODES.get(jc[:2].upper())


def _md(s: str) -> tuple[int, int]:
    m, d = s.split("-")
    return int(m), int(d)


def pause_window(state: str | None, d: date, settings: dict) -> dict | None:
    """Return {'start': date, 'end': date, 'label': str} if d falls in a notified pause."""
    windows = (settings.get("pause_windows") or {}).get(state or "", [])
    for w in windows:
        try:
            fm, fd = _md(w["from"])
            tm, td = _md(w["to"])
        except (KeyError, ValueError):
            continue
        wraps = (tm, td) < (fm, fd)
        for y in (d.year - 1, d.year):
            try:
                start = date(y, fm, fd)
                end = date(y + 1 if wraps else y, tm, td)
            except ValueError:
                continue
            if start <= d <= end:
                return {"start": start, "end": end, "label": w.get("label", "")}
    return None


def merge_settings(stored: dict | None) -> dict:
    out = {k: (v.copy() if isinstance(v, dict) else v) for k, v in DEFAULT_SETTINGS.items()}
    for k, v in (stored or {}).items():
        out[k] = v
    return out
