"""Numbers said as digits, Hindi words, English words or Odia words.

"chaudah", "fourteen", "चौदह", "ଚଉଦ" and "14" all become 14.
"""
from __future__ import annotations

from .lexicon import DEDH, ENGLISH_TENS, ENGLISH_UNITS, HUNDRED, NUMBER_WORDS, SAVA
from .normalize import Token


def _single(tok: Token) -> int | None:
    if tok.key.isdigit():
        return int(tok.key)
    return NUMBER_WORDS.get(tok.key)


def parse_number_at(tokens: list[Token], i: int) -> tuple[int, int] | None:
    """Parse a number starting at tokens[i]. Returns (value, tokens_consumed) or None.

    Handles: digits, single Hindi/Odia/English words, "ek sau bees" (120),
    "sava sau" (125), "dedh sau" (150), "twenty one", "one hundred twenty".
    """
    if i >= len(tokens):
        return None
    t = tokens[i]
    nxt = tokens[i + 1] if i + 1 < len(tokens) else None

    # sava sau / dedh sau
    if t.key in SAVA and nxt is not None and nxt.key in HUNDRED:
        return 125, 2
    if t.key in DEDH and nxt is not None and nxt.key in HUNDRED:
        return 150, 2

    # English compounds: "twenty one", "one hundred twenty five"
    if t.key in ENGLISH_TENS:
        val = ENGLISH_TENS[t.key]
        if nxt is not None and nxt.key in ENGLISH_UNITS and ENGLISH_UNITS[nxt.key] > 0:
            return val + ENGLISH_UNITS[nxt.key], 2
        return val, 1

    v = _single(t)
    if v is None:
        return None

    # "<n> sau <m>" e.g. "ek sau bees" = 120, "one hundred twenty"
    if nxt is not None and nxt.key in HUNDRED and 1 <= v <= 9 and not t.key.isdigit():
        total = v * 100
        consumed = 2
        rest = parse_number_at(tokens, i + 2)
        if rest is not None and rest[0] < 100:
            total += rest[0]
            consumed += rest[1]
        return total, consumed
    if t.key in HUNDRED:  # bare "sau" possibly followed by a number: "sau bees" = 120
        rest = parse_number_at(tokens, i + 1)
        if rest is not None and 0 < rest[0] < 100:
            return 100 + rest[0], 1 + rest[1]
        return 100, 1
    return v, 1


def is_number_token(tok: Token) -> bool:
    return tok.key.isdigit() or tok.key in NUMBER_WORDS or tok.key in ENGLISH_TENS
