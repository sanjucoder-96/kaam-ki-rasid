"""Text normalisation and tokenisation for Hindi, Hinglish, Odia, Telugu and Kannada speech transcripts.

Speech-to-text output for the same sentence can arrive in Devanagari, Odia, Telugu or Kannada script or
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
TELUGU_DIGITS = str.maketrans("౦౧౨౩౪౫౬౭౮౯", "0123456789")
KANNADA_DIGITS = str.maketrans("೦೧೨೩೪೫೬೭೮೯", "0123456789")

_NUKTA = "़"
_ODIA_NUKTA = "଼"
_OTHER_NUKTAS = ("఼", "಼")  # Telugu, Kannada
_ZW = ("‌", "‍", "﻿")

# Punctuation that separates tokens. "/" and "-" are kept as their own tokens because
# job card numbers use them.
_SPLIT_RE = re.compile(r"[\s,;:!?\"'()\[\]{}<>|।॥“”‘’…]+")
_SPLIT_KEEP_RE = re.compile("(" + _SPLIT_RE.pattern + ")")
_BREAKS = ",;!?।॥…"
_DIGIT_BOUNDARY_RE = re.compile(r"(?<=\d)(?=[^\d\s/\-.])|(?<=[^\d\s/\-.])(?=\d)")
_ORDINAL_RE = re.compile(r"\b(\d{1,2})\s?(st|nd|rd|th)\b", re.IGNORECASE)
# "14వ" (Telugu) and "14ನೇ" (Kannada) are "14th"
_INDIC_ORDINAL_RE = re.compile(r"(\d{1,2})\s?(?:వ|ನೇ|ನೆಯ|ನೆ)(?![\u0C00-\u0CFF])")


def to_ascii_digits(text: str) -> str:
    return text.translate(DEVA_DIGITS).translate(ODIA_DIGITS).translate(TELUGU_DIGITS).translate(KANNADA_DIGITS)


def key(word: str) -> str:
    """Matching key: NFC, no nukta, chandrabindu -> anusvara, no zero-width chars, lower."""
    s = unicodedata.normalize("NFC", word)
    s = s.replace(_NUKTA, "").replace(_ODIA_NUKTA, "")
    for n in _OTHER_NUKTAS:
        s = s.replace(n, "")
    s = s.replace("ँ", "ं").replace("ଁ", "ଂ").replace("ఁ", "ం").replace("ಁ", "ಂ")
    for z in _ZW:
        s = s.replace(z, "")
    return s.lower().strip(".")


@dataclass
class Token:
    surface: str
    key: str
    brk: bool = False  # a comma, full stop or danda came just before it: names and villages never run across one

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"Tok({self.surface})"


def clean(text: str) -> str:
    text = unicodedata.normalize("NFC", text or "")
    text = to_ascii_digits(text)
    text = _ORDINAL_RE.sub(r"\1", text)
    text = _INDIC_ORDINAL_RE.sub(r"\1", text)
    text = text.replace("ఈ రోజు", "ఈరోజు")  # Telugu "this day" is "today", not a day count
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
    brk = False
    for i, part in enumerate(_SPLIT_KEEP_RE.split(text)):
        if i % 2:  # a separator
            brk = brk or any(c in _BREAKS for c in part)
            continue
        if part.startswith("."):
            brk = True
        bare = part.strip(".")
        if bare:
            tokens.append(Token(bare, key(bare), brk))
            brk = False
        if part.endswith(".") and not re.fullmatch(r"(?:[A-Za-z]\.)+", part):  # "A.P." is not a full stop
            brk = True
    return tokens


def script_of(text: str) -> dict[str, int]:
    """Count letters by script: deva, odia, telugu, kannada, latin, other_indic, other."""
    counts = {"deva": 0, "odia": 0, "telugu": 0, "kannada": 0, "latin": 0, "other_indic": 0, "other": 0}
    for ch in text:
        if not ch.isalpha() and not ("ऀ" <= ch <= "ൿ"):
            continue
        cp = ord(ch)
        if 0x0900 <= cp <= 0x097F:
            counts["deva"] += 1
        elif 0x0B00 <= cp <= 0x0B7F:
            counts["odia"] += 1
        elif 0x0C00 <= cp <= 0x0C7F:
            counts["telugu"] += 1
        elif 0x0C80 <= cp <= 0x0CFF:
            counts["kannada"] += 1
        elif ch.isascii():
            counts["latin"] += 1
        elif 0x0980 <= cp <= 0x0DFF or 0x0600 <= cp <= 0x06FF:
            counts["other_indic"] += 1
        else:
            counts["other"] += 1
    return counts


def detect_script_language(text: str) -> str | None:
    """'hi' for Devanagari, 'od' for Odia, 'te' for Telugu, 'kn' for Kannada, 'other' for another
    Indic/Arabic script, 'latin' for romanised text, None when there is nothing to judge.
    (The call's language never follows this; it only tells a language the app doesn't speak.)"""
    c = script_of(text)
    total = sum(c.values())
    if total < 2:
        return None
    if c["odia"] / total >= 0.5:
        return "od"
    if c["deva"] / total >= 0.5:
        return "hi"
    if c["telugu"] / total >= 0.5:
        return "te"
    if c["kannada"] / total >= 0.5:
        return "kn"
    if (c["other_indic"] + c["other"]) / total >= 0.5:
        return "other"
    if c["latin"] / total >= 0.5:
        return "latin"
    return None


# ---------------------------------------------------------------- word endings
# Odia, Telugu and Kannada glue case endings onto words: "ସୋମବାରରୁ" (from Monday), "తెలుగులో" (in Telugu),
# "ಸೋಮವಾರದಿಂದ" (from Monday), "ಹದಿನಾಲ್ಕರಿಂದ" (from the 14th), "పద్నాలుగో" (14th). stems() gives the bare
# words to look up when the whole word isn't known. Longest endings first.
_ODIA_ENDINGS = ("ରୁ", "ରେ", "ର", "କୁ", "ଟି", "ଟା")
_TE_ENDINGS = ("నుండి", "నుంచి", "లో", "కు", "కి", "తో", "వ", "న")
_KN_ENDINGS = ("ಿನಿಂದ", "ದಿಂದ", "ರಿಂದ", "ಯಿಂದ", "ನಿಂದ", "ಿಂದ", "ದಲ್ಲಿ", "ಯಲ್ಲಿ", "ನಲ್ಲಿ", "ಲ್ಲಿ", "ರಂದು", "ನೇ",
               "ಕ್ಕೆ", "ಗೆ", "ದ", "ರ", "ಯ", "ನ")
_TE_U, _TE_I = "ు", "ి"
_KN_U = "ು"


def stems(k: str) -> list[str]:
    """Possible bare forms of a key (never the key itself), most likely first."""
    if not k:
        return []
    first = k[0]
    out: list[str] = []
    if "଀" <= first <= "୿":
        for suf in _ODIA_ENDINGS:
            if k.endswith(suf) and len(k) > len(suf) + 1:
                out.append(k[: -len(suf)])
                break
    elif "ఀ" <= first <= "౿":
        if k.endswith("ో") and len(k) > 2:  # ordinal: పద్నాలుగో -> పద్నాలుగు, పదో -> పది, ఒకటో -> ఒకటి
            b = k[:-1]
            out += [b + _TE_U, b + _TE_I, b]
        if k.endswith("య్యో") or k.endswith("య్యవ"):  # ఇరవయ్యో (20th) -> ఇరవై
            out.append(k[:-4] + "ై")
        for suf in _TE_ENDINGS:
            if k.endswith(suf) and len(k) - len(suf) >= 2:
                b = k[: -len(suf)]
                out += [b, b + _TE_U, b + _TE_I]
    elif "ಀ" <= first <= "೿":
        for suf in _KN_ENDINGS:
            if k.endswith(suf) and len(k) - len(suf) >= 2:
                b = k[: -len(suf)]
                out += [b, b + _KN_U]
                if b.endswith("ಿ"):  # ತೆಲುಗಿ(ನಲ್ಲಿ) -> ತೆಲುಗು
                    out.append(b[:-1] + _KN_U)
    return out
