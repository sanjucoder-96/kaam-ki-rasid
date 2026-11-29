"""Text normalisation and tokenisation for Hindi, Hinglish and Odia speech transcripts.

Speech-to-text output for the same sentence can arrive in Devanagari, Odia script or
Latin letters, with or without nukta / chandrabindu, and with Indic or ASCII digits.
Everything downstream matches on a *key* form that removes those differences, while the
original *surface* form is kept so names and villages are stored exactly as heard.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

DEVA_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
ODIA_DIGITS = str.maketrans("୦୧୨୩୪୫୬୭୮୯", "0123456789")

_NUKTA = "़"
_ODIA_NUKTA = "଼"
_ZW = ("‌", "‍", "﻿")

# Punctuation that separates tokens. "/" and "-" are kept as their own tokens because
# job card numbers use them.
_SPLIT_RE = re.compile(r"[\s,;:!?\"'()\[\]{}<>|।॥“”‘’…]+")
_DIGIT_BOUNDARY_RE = re.compile(r"(?<=\d)(?=[^\d\s/\-.])|(?<=[^\d\s/\-.])(?=\d)")
_ORDINAL_RE = re.compile(r"\b(\d{1,2})\s?(st|nd|rd|th)\b", re.IGNORECASE)


def to_ascii_digits(text: str) -> str:
    return text.translate(DEVA_DIGITS).translate(ODIA_DIGITS)


def key(word: str) -> str:
    """Matching key: NFC, no nukta, chandrabindu -> anusvara, no zero-width chars, lower."""
    s = unicodedata.normalize("NFC", word)
    s = s.replace(_NUKTA, "").replace(_ODIA_NUKTA, "")
    s = s.replace("ँ", "ं").replace("ଁ", "ଂ")
    for z in _ZW:
        s = s.replace(z, "")
    return s.lower().strip(".")


@dataclass
class Token:
    surface: str
    key: str

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"Tok({self.surface})"


def clean(text: str) -> str:
    text = unicodedata.normalize("NFC", text or "")
    text = to_ascii_digits(text)
    text = _ORDINAL_RE.sub(r"\1", text)
    return text.strip()


def tokenize(text: str) -> list[Token]:
    """Split into tokens; '/' and '-' become separate tokens; digits split from letters."""
    text = clean(text)
    text = text.replace("/", " / ")
    # A hyphen between two letters (e.g. "ek-ek") is a space; between digits keep it.
    text = re.sub(r"(?<=\d)-(?=\d)", " - ", text)
    text = re.sub(r"(?<=[A-Za-z])-(?=\d)|(?<=\d)-(?=[A-Za-z])", " - ", text)
    text = text.replace("-", " - ")
    text = _DIGIT_BOUNDARY_RE.sub(" ", text)
    tokens: list[Token] = []
    for part in _SPLIT_RE.split(text):
        part = part.strip(".")
        if not part:
            continue
        tokens.append(Token(part, key(part)))
    return tokens


def script_of(text: str) -> dict[str, int]:
    """Count letters by script: deva, odia, latin, other_indic, other."""
    counts = {"deva": 0, "odia": 0, "latin": 0, "other_indic": 0, "other": 0}
    for ch in text:
        if not ch.isalpha() and not ("ऀ" <= ch <= "ൿ"):
            continue
        cp = ord(ch)
        if 0x0900 <= cp <= 0x097F:
            counts["deva"] += 1
        elif 0x0B00 <= cp <= 0x0B7F:
            counts["odia"] += 1
        elif ch.isascii():
            counts["latin"] += 1
        elif 0x0980 <= cp <= 0x0DFF or 0x0600 <= cp <= 0x06FF:
            counts["other_indic"] += 1
        else:
            counts["other"] += 1
    return counts


def detect_script_language(text: str) -> str | None:
    """'hi' for Devanagari, 'od' for Odia, 'other' for another Indic/Arabic script,
    'latin' for romanised text, None when there is nothing to judge."""
    c = script_of(text)
    total = sum(c.values())
    if total < 2:
        return None
    if c["odia"] / total >= 0.5:
        return "od"
    if c["deva"] / total >= 0.5:
        return "hi"
    if (c["other_indic"] + c["other"]) / total >= 0.5:
        return "other"
    if c["latin"] / total >= 0.5:
        return "latin"
    return None
