"""Turn spoken date phrases into exact dates.

Handles "1 December", "1st December", "पहली दिसंबर", "ek tareekh", "agle Somvar",
"kal", "parson", "दिसंबर की 5 तारीख", "is mahine ki 5 tareekh", "1/12", Odia forms like
"ଡିସେମ୍ବର 1 ରୁ", Telugu ("డిసెంబర్ 14 నుండి", "పద్నాలుగో తేదీ", "వచ్చే సోమవారం", "రేపటి నుండి") and
Kannada ("ಡಿಸೆಂಬರ್ 14ರಿಂದ", "ಮುಂದಿನ ಸೋಮವಾರದಿಂದ", "ನಾಳೆಯಿಂದ"). When the month is unclear the next
matching date is chosen.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from .lexicon import (DATE_WORDS, DAY_AFTER_WORDS, MONTH_UNIT_WORDS, MONTHS, NEXT_WORDS, ORDINAL_WORDS,
                      THIS_WORDS, TODAY_WORDS, TOMORROW_WORDS, WEEKDAYS)
from .normalize import Token, stems
from .numbers import parse_number_at, tens_unit

_LINKERS = {"ki", "ke", "ka", "की", "के", "का", "ର"}


@dataclass
class DateHit:
    value: date
    start: int
    end: int  # exclusive token index
    kind: str


def _lookup(k: str, table: dict):
    """table[k], or table[bare word] when an ending is glued on ("ସୋମବାରରୁ", "ಸೋಮವಾರದಿಂದ")."""
    if k in table:
        return table[k]
    for b in stems(k):
        if b in table:
            return table[b]
    return None


def _is(tok: Token, words: set[str]) -> bool:
    return tok.key in words or any(b in words for b in stems(tok.key))


def month_of(tok: Token) -> int | None:
    return _lookup(tok.key, MONTHS)


def weekday_of(tok: Token) -> int | None:
    return _lookup(tok.key, WEEKDAYS)


def _is_date_word(tok: Token) -> bool:
    return _is(tok, DATE_WORDS)


def _day_at(tokens: list[Token], i: int) -> tuple[int, int] | None:
    """A day of the month starting at tokens[i]: (day, tokens used). One word, or tens + units
    ("ఇరవై ఒకటి", "twenty one")."""
    if i < 0 or i >= len(tokens):
        return None
    t = tokens[i]
    if t.key in ORDINAL_WORDS:
        return ORDINAL_WORDS[t.key], 1
    tu = tens_unit(tokens, i)
    if tu:
        return tu if 1 <= tu[0] <= 31 else None
    r = parse_number_at(tokens, i)
    if r and 1 <= r[0] <= 31 and r[1] == 1:
        return r
    return None


def _day_before(tokens: list[Token], end: int) -> tuple[int, int] | None:
    """A day of the month ending at tokens[end] (inclusive): (day, start index)."""
    if end >= 1:
        tu = tens_unit(tokens, end - 1)
        if tu and 1 <= tu[0] <= 31:
            return tu[0], end - 1
    dm = _day_at(tokens, end)
    if dm and dm[1] == 1:
        return dm[0], end
    return None


def _year_at(tokens: list[Token], i: int) -> int | None:
    if 0 <= i < len(tokens) and tokens[i].key.isdigit() and len(tokens[i].key) == 4:
        y = int(tokens[i].key)
        if 2020 <= y <= 2100:
            return y
    return None


def _safe(y: int, m: int, d: int) -> date | None:
    try:
        return date(y, m, d)
    except ValueError:
        return None


def resolve_day_month(today: date, d: int, m: int, year: int | None = None) -> date | None:
    if year:
        return _safe(year, m, d)
    this_year = _safe(today.year, m, d)
    if this_year and this_year >= today:
        return this_year
    if this_year and (today - this_year).days <= 180:
        return this_year  # recently past: let validation say "already passed"
    return _safe(today.year + 1, m, d) or this_year


def resolve_day_only(today: date, d: int, month_offset: int | None = None) -> date | None:
    """Next date with day-of-month d, on or after today (or in this/next month if given)."""
    if month_offset is not None:
        m = today.month + month_offset
        y = today.year + (m - 1) // 12
        m = (m - 1) % 12 + 1
        return _safe(y, m, d)
    y, m = today.year, today.month
    for _ in range(14):
        c = _safe(y, m, d)
        if c and c >= today:
            return c
        m += 1
        if m > 12:
            m, y = 1, y + 1
    return None


def next_weekday(today: date, wd: int, allow_today: bool = False) -> date:
    delta = (wd - today.weekday()) % 7
    if delta == 0 and not allow_today:
        delta = 7
    return today + timedelta(days=delta)


def _month_context(tokens: list[Token], lo: int, hi: int) -> int | None:
    """'is mahine' -> 0, 'agle mahine' -> 1 within tokens[lo:hi]."""
    for j in range(max(lo, 0), min(hi, len(tokens))):
        if tokens[j].key in MONTH_UNIT_WORDS and j > 0:
            prev = tokens[j - 1].key
            if prev in NEXT_WORDS:
                return 1
            if prev in THIS_WORDS:
                return 0
    return None


def find_date(tokens: list[Token], today: date, skip: set[int] | None = None) -> DateHit | None:
    """Return the first date expression in tokens (ignoring indexes in skip)."""
    skip = skip or set()
    n = len(tokens)
    for i in range(n):
        if i in skip:
            continue
        t = tokens[i]

        # numeric: 1/12, 1-12-2026, 01.12
        if t.key.isdigit() and i + 2 < n and tokens[i + 1].key in {"/", "-", "."} and tokens[i + 2].key.isdigit():
            d, m = int(t.key), int(tokens[i + 2].key)
            if 1 <= d <= 31 and 1 <= m <= 12 and len(tokens[i + 2].key) <= 2 and len(t.key) <= 2:
                year = None
                end = i + 3
                if i + 4 < n and tokens[i + 3].key in {"/", "-", "."} and tokens[i + 4].key.isdigit():
                    yk = tokens[i + 4].key
                    year = int(yk) + (2000 if len(yk) == 2 else 0)
                    end = i + 5
                v = resolve_day_month(today, d, m, year)
                if v:
                    return DateHit(v, i, end, "numeric")

        m = month_of(t)
        if m:
            # day before month: "1 December", "पहली दिसंबर", "1 tareekh December", "ఇరవై ఒకటి డిసెంబర్"
            for back in (1, 2):
                if i - back in skip:
                    break
                db = _day_before(tokens, i - back)
                if db and (back == 1 or _is_date_word(tokens[i - 1])) and db[1] not in skip:
                    year = _year_at(tokens, i + 1)
                    v = resolve_day_month(today, db[0], m, year)
                    if v:
                        return DateHit(v, db[1], i + 1 + (1 if year else 0), "day_month")
            # month before day: "December 1", "दिसंबर की 5 तारीख", "డిసెంబర్ పద్నాలుగో తేదీ", "ಡಿಸೆಂಬರ್ 14ರಿಂದ"
            j = i + 1
            if j < n and tokens[j].key in _LINKERS:
                j += 1
            dm = _day_at(tokens, j)
            if dm:
                end = j + dm[1]
                if end < n and _is_date_word(tokens[end]):
                    end += 1
                year = _year_at(tokens, end)
                v = resolve_day_month(today, dm[0], m, year)
                if v:
                    return DateHit(v, i, end + (1 if year else 0), "day_month")

        if _is_date_word(t):
            db = _day_before(tokens, i - 1)
            if db and db[1] not in skip and (i - 1) not in skip:
                ctx = _month_context(tokens, i - 5, i)
                v = resolve_day_only(today, db[0], ctx)
                if v:
                    return DateHit(v, db[1], i + 1, "day_only")
            dm = _day_at(tokens, i + 1)
            if dm:
                v = resolve_day_only(today, dm[0])
                if v:
                    return DateHit(v, i, i + 1 + dm[1], "day_only")

        wd = weekday_of(t)
        if wd is not None:
            allow_today = i > 0 and tokens[i - 1].key in THIS_WORDS
            start = i - 1 if i > 0 and (tokens[i - 1].key in NEXT_WORDS or tokens[i - 1].key in THIS_WORDS) else i
            return DateHit(next_weekday(today, wd, allow_today), start, i + 1, "weekday")

        if _is(t, TODAY_WORDS):
            return DateHit(today, i, i + 1, "relative")
        if _is(t, TOMORROW_WORDS):
            return DateHit(today + timedelta(days=1), i, i + 1, "relative")
        if _is(t, DAY_AFTER_WORDS):
            return DateHit(today + timedelta(days=2), i, i + 1, "relative")
    return None


def find_bare_day(tokens: list[Token], today: date) -> DateHit | None:
    """When we asked 'from which date?', a bare '5' or 'paanch' means the next 5th."""
    for i, t in enumerate(tokens):
        dm = _day_at(tokens, i)
        if dm:
            v = resolve_day_only(today, dm[0])
            if v:
                return DateHit(v, i, i + dm[1], "day_only")
    return None
