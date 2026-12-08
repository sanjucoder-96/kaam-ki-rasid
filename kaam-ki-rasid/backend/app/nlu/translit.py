"""Readable Latin spelling of Devanagari / Odia / Telugu / Kannada names for subtitles and the dashboard.

Simple rule-based transliteration with Hindi schwa deletion (रामपुर -> Rampur,
रमेश -> Ramesh, कमला -> Kamla). Telugu and Kannada words keep their final vowel
(సునీత -> Sunita, ರಾಮಪುರ -> Ramapura, రామాపురం -> Ramapuram). Good enough for display;
the original script is what gets stored and printed on the application.
"""
from __future__ import annotations

import unicodedata

_DEVA_CONS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "n", "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ञ": "n",
    "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n", "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m", "य": "y", "र": "r", "ल": "l", "व": "v", "श": "sh",
    "ष": "sh", "स": "s", "ह": "h", "ळ": "l",
}
_DEVA_NUKTA_CONS = {"क": "q", "ख": "kh", "ग": "gh", "ज": "z", "ड": "r", "ढ": "rh", "फ": "f", "य": "y"}
_DEVA_VOWELS = {"अ": "a", "आ": "a", "इ": "i", "ई": "i", "उ": "u", "ऊ": "u", "ऋ": "ri", "ए": "e", "ऐ": "ai",
                "ओ": "o", "औ": "au", "ऑ": "o", "ऍ": "e"}
_DEVA_MATRAS = {"ा": "a", "ि": "i", "ी": "i", "ु": "u", "ू": "u", "ृ": "ri", "े": "e", "ै": "ai", "ो": "o",
                "ौ": "au", "ॉ": "o", "ॅ": "e"}

_ODIA_CONS = {
    "କ": "k", "ଖ": "kh", "ଗ": "g", "ଘ": "gh", "ଙ": "n", "ଚ": "ch", "ଛ": "chh", "ଜ": "j", "ଝ": "jh", "ଞ": "n",
    "ଟ": "t", "ଠ": "th", "ଡ": "d", "ଢ": "dh", "ଣ": "n", "ତ": "t", "ଥ": "th", "ଦ": "d", "ଧ": "dh", "ନ": "n",
    "ପ": "p", "ଫ": "ph", "ବ": "b", "ଭ": "bh", "ମ": "m", "ଯ": "j", "ୟ": "y", "ର": "r", "ଲ": "l", "ଳ": "l",
    "ଵ": "v", "ୱ": "w", "ଶ": "s", "ଷ": "s", "ସ": "s", "ହ": "h",
}
_ODIA_NUKTA_CONS = {"ଡ": "r", "ଢ": "rh"}
_ODIA_VOWELS = {"ଅ": "a", "ଆ": "a", "ଇ": "i", "ଈ": "i", "ଉ": "u", "ଊ": "u", "ଋ": "ri", "ଏ": "e", "ଐ": "ai",
                "ଓ": "o", "ଔ": "au"}
_ODIA_MATRAS = {"ା": "a", "ି": "i", "ୀ": "i", "ୁ": "u", "ୂ": "u", "ୃ": "ri", "େ": "e", "ୈ": "ai", "ୋ": "o",
                "ୌ": "au"}

_NASAL = {"ं", "ँ", "ଂ", "ଁ"}
_VISARGA = {"ः", "ଃ"}
_VIRAMA = {"्", "୍"}
_NUKTA = {"़", "଼"}
_LABIALS = {"p", "ph", "b", "bh", "m"}


class _Syl:
    __slots__ = ("cons", "vowel", "inherent", "nasal", "visarga")

    def __init__(self, cons: str, vowel: str, inherent: bool):
        self.cons = cons
        self.vowel = vowel
        self.inherent = inherent
        self.nasal = False
        self.visarga = False


def _syllables(word: str, cons_map, nukta_map, vowel_map, matra_map) -> list[_Syl]:
    syls: list[_Syl] = []
    chars = list(unicodedata.normalize("NFD", word))
    i = 0
    while i < len(chars):
        ch = chars[i]
        if ch in cons_map:
            c = cons_map[ch]
            if i + 1 < len(chars) and chars[i + 1] in _NUKTA:
                c = nukta_map.get(ch, c)
                i += 1
            syl = _Syl(c, "a", True)
            if i + 1 < len(chars):
                nx = chars[i + 1]
                if nx in matra_map:
                    syl.vowel, syl.inherent = matra_map[nx], False
                    i += 1
                elif nx in _VIRAMA:
                    syl.vowel, syl.inherent = "", False
                    i += 1
            syls.append(syl)
        elif ch in vowel_map:
            syls.append(_Syl("", vowel_map[ch], False))
        elif ch in _NASAL and syls:
            syls[-1].nasal = True
        elif ch in _VISARGA and syls:
            syls[-1].visarga = True
        elif ch.isascii() and ch.isalnum():
            syls.append(_Syl(ch, "", False))
        i += 1
    return syls


def _schwa_delete(syls: list[_Syl]) -> None:
    n = len(syls)
    if n <= 1:
        return
    last = syls[-1]
    if last.inherent and not last.nasal and not last.visarga and last.cons:
        last.vowel = ""
    for i in range(n - 2, 0, -1):
        s = syls[i]
        if not s.inherent or s.nasal or s.visarga or not s.cons:
            continue
        prev, nxt = syls[i - 1], syls[i + 1]
        if prev.vowel and nxt.cons and nxt.vowel:
            s.vowel = ""


def _render(syls: list[_Syl]) -> str:
    out = []
    for i, s in enumerate(syls):
        out.append(s.cons + s.vowel)
        if s.nasal:
            nxt = syls[i + 1].cons if i + 1 < len(syls) else ""
            out.append("m" if nxt in _LABIALS else "n")
        if s.visarga:
            out.append("h")
    return "".join(out)


# Telugu (U+0C00) and Kannada (U+0C80) follow Devanagari's layout (U+0900), so a word is shifted onto Devanagari
# and read with its tables, plus the short e / o that Hindi lacks. These words are not shortened (no schwa
# deletion), and a final ం / ಂ is "m".
_DRAVIDIAN = {"\u0c00": 0x0C00, "\u0c80": 0x0C80}
_DRAV_CONS = {**_DEVA_CONS, "ऱ": "r", "ऴ": "l"}
_DRAV_VOWELS = {**_DEVA_VOWELS, "ऎ": "e", "ऒ": "o"}
_DRAV_MATRAS = {**_DEVA_MATRAS, "ॆ": "e", "ॊ": "o"}


def _dravidian_base(word: str) -> int | None:
    for c in word:
        if "\u0c00" <= c <= "\u0c7f":
            return 0x0C00
        if "\u0c80" <= c <= "\u0cff":
            return 0x0C80
    return None


def _word(word: str) -> str:
    if any("ऀ" <= c <= "ॿ" for c in word):
        syls = _syllables(word, _DEVA_CONS, _DEVA_NUKTA_CONS, _DEVA_VOWELS, _DEVA_MATRAS)
    elif any("଀" <= c <= "୿" for c in word):
        syls = _syllables(word, _ODIA_CONS, _ODIA_NUKTA_CONS, _ODIA_VOWELS, _ODIA_MATRAS)
    elif (base := _dravidian_base(word)) is not None:
        word = unicodedata.normalize("NFC", word)  # composed vowel signs (ై, ೀ, ೋ) shift onto single Hindi signs
        deva = "".join(chr(ord(c) - base + 0x0900) if base <= ord(c) < base + 0x80 else c for c in word)
        syls = _syllables(deva, _DRAV_CONS, _DEVA_NUKTA_CONS, _DRAV_VOWELS, _DRAV_MATRAS)
        out = _render(syls)
        if syls and syls[-1].nasal and out.endswith("n"):
            out = out[:-1] + "m"
        return out
    else:
        return word
    _schwa_delete(syls)
    return _render(syls)


def to_roman(text: str, title: bool = True) -> str:
    if not text:
        return text
    words = [_word(w) for w in text.split()]
    out = " ".join(words)
    if title:
        out = " ".join(w[:1].upper() + w[1:] if w and not w[:1].isdigit() else w for w in out.split(" "))
    return out


def is_latin(text: str) -> bool:
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and all(c.isascii() for c in letters)
