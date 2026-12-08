"""Numbers said as digits, Hindi words, English words, Odia, Telugu or Kannada words.

"chaudah", "fourteen", "चौदह", "ଚଉଦ", "పద్నాలుగు", "ಹದಿನಾಲ್ಕು" and "14" all become 14.
"""
from __future__ import annotations

from .lexicon import DEDH, HUNDRED, NUMBER_WORDS, SAVA, TENS, UNITS
from .normalize import Token, stems


def word_value(k: str) -> int | None:
    """The number a word stands for, also with an ending glued on ("ಹದಿನಾಲ್ಕರಿಂದ" = from the 14th,
    "పద్నాలుగో" = 14th)."""
    if k in NUMBER_WORDS:
        return NUMBER_WORDS[k]
    for b in stems(k):
        if b in NUMBER_WORDS:
            return NUMBER_WORDS[b]
    return None


def _single(tok: Token) -> int | None:
    if tok.key.isdigit():
        return int(tok.key)
    return word_value(tok.key)


def _unit(tok: Token) -> int | None:
    if tok.key in UNITS:
        return UNITS[tok.key]
    v = word_value(tok.key)
    return v if v is not None and 1 <= v <= 9 and not tok.key.isdigit() else None


def tens_unit(tokens: list[Token], i: int) -> tuple[int, int] | None:
    """'twenty one', 'ఇరవై ఒకటి', 'ಮೂವತ್ತು ಒಂದು': a tens word and a unit word. Returns (value, 2) or None."""
    if i + 1 >= len(tokens) or tokens[i].key not in TENS:
        return None
    u = _unit(tokens[i + 1])
    return (TENS[tokens[i].key] + u, 2) if u else None


def parse_number_at(tokens: list[Token], i: int) -> tuple[int, int] | None:
    """Parse a number starting at tokens[i]. Returns (value, tokens_consumed) or None.

    Handles: digits, single Hindi/Odia/English/Telugu/Kannada words, "ek sau bees" (120),
    "sava sau" (125), "dedh sau" (150), "twenty one", "ఇరవై ఒకటి", "one hundred twenty", "నూట ఇరవై ఐదు".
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

    # tens + units: "twenty one", "ఇరవై ఒకటి"
    tu = tens_unit(tokens, i)
    if tu:
        return tu
    if t.key in TENS:
        return TENS[t.key], 1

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
    if t.key in HUNDRED:  # bare "sau" possibly followed by a number: "sau bees" = 120, "నూట ఇరవై ఐదు" = 125
        rest = parse_number_at(tokens, i + 1)
        if rest is not None and 0 < rest[0] < 100:
            return 100 + rest[0], 1 + rest[1]
        return 100, 1
    return v, 1


def is_number_token(tok: Token) -> bool:
    return tok.key.isdigit() or word_value(tok.key) is not None or tok.key in TENS
