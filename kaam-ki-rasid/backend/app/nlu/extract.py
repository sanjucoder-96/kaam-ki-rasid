"""Rule-based field extraction (used when no LLM key is set, and as the LLM fallback).

It only fills a field when the caller actually said it - it never guesses. The
`target` argument tells it which single field we just asked for, so a bare answer
like "रामपुर" or "पंद्रह" can be read as that field.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from .dates import DateHit, find_bare_day, find_date, month_of, weekday_of
from .lexicon import (ALSO_WORDS, APP_OBJECT, AUTHORITY, CARD_WORDS, CONFUSED_PHRASES, CONJ, COPULA, DASH_WORDS, DAY_UNIT_WORDS,
                      DELETE_OBJECT, DELETE_VERB, DIGIT_WORDS, GOT_PHRASES, MONEY_WORDS, REPEAT_ALONE, REPEAT_PHRASES,
                      SAY_VERBS, WORK_WORDS, FIELD_MENTIONS, FROM_WORDS, JC_FILLER, JOB_CARD_ANCHOR, LANG_IN, LANG_VERBS,
                      LANG_WORDS, LETTER_NAMES, MONTH_UNIT_WORDS, NAME_WORDS, NEG_ENDINGS, NO_WORDS, NOTHING_PHRASES,
                      NUMBER_WORD, OFF_TOPIC, ORDINAL_WORDS, POSSESSIVES, REFUSE_PHRASES, RELATIONS, SELF_NO_COPULA,
                      SELF_PRONOUNS, SENSITIVE, SLASH_WORDS, SPEAKING, STATE_CODES, STOP_FIRM, STOP_OBJECT, STOP_SOFT,
                      STOP_VERB, STOPWORDS, TO_PERSON, VILLAGE_WORDS, WEEK_UNIT_WORDS, YES_STRONG, YES_WEAK)
from .normalize import Token, detect_script_language, key, stems, tokenize
from .lexicon import DATE_WORDS, HUNDRED, NEG_TAKE, NOT_WORDS, REFUSE_WORDS, TAKE_VERBS
from .lexicon import (HELD_AT, HELD_NOT, HELD_VERBS, HOLDER_ROLE, IN_WORDS, IS_WORDS, JOB_CARD_ANCHOR as _JC_ANCHOR,
                      RETURN_VERBS)
from .numbers import is_number_token, parse_number_at, word_value

_TO = {"ko", "को", "ke", "के", "କୁ", "ku"}
_ALSO = ALSO_WORDS
_INTERJECTIONS = {"अरे", "हाँ", "हां", "जी", "ji", "arre", "are", "achha", "अच्छा", "ok", "okay", "ओके"}
# "సునీతకు" / "ಸುನೀತಾಗೆ" (to Sunita): the name without the "to"
_DATIVE = tuple(key(w) for w in ("కు", "ಗೆ"))


def _in(k: str, s: set[str]) -> bool:
    return k in s or any(b in s for b in stems(k))


def _rel_of(k: str) -> str | None:
    if k in RELATIONS:
        return RELATIONS[k]
    return next((RELATIONS[b] for b in stems(k) if b in RELATIONS), None)


@dataclass
class Extraction:
    names: list[dict] | None = None          # [{"name": "रमेश", "rel": None}, {"name": "सुनीता", "rel": "पत्नी"}]
    names_append: bool = False               # "... bhi" -> add to existing list
    job_card: str | None = None              # canonical "BH-05-002-014-001/245"
    job_card_heard: str | None = None        # what we heard after "job card", even if invalid
    village: str | None = None
    start_date: date | None = None
    start_date_kind: str | None = None
    days: int | None = None
    yes_no: str | None = None                # "yes" | "no"
    confused: bool = False                   # "समझ नहीं आया", "पता नहीं", "తెలియదు": never read as a no
    confused_only: bool = False              # nothing but confusion (or "say again"): no field is in these words
    repeat: bool = False                     # "फिर से बोलिए", "మళ్ళీ చెప్పండి": say the question again
    work_no_pay: bool = False                # "काम मिला पर पैसा नहीं मिला": work came, the wages didn't
    pay_no: bool = False                     # the wages (money) didn't come
    work_said: bool = False                  # the answer names the work itself ("काम", "పని", "ಕೆಲಸ", "କାମ")
    nothing_wrong: bool = False
    delete_request: bool = False
    stop_calls: bool = False                 # "ab call mat karo"
    refused: bool = False                    # v1.6.0: "पंचायत ने आवेदन नहीं लिया", "పావతి ఇవ్వలేదు": the application refused
    card_held: str | None = None             # v1.6.0: "कार्ड मुखिया जी के पास है": who holds the job card (head,
                                             # panchayat, staff or other); the call goes on without its number
    sensitive: bool = False
    off_topic: bool = False
    mentions: set[str] = field(default_factory=set)
    script_lang: str | None = None           # "hi" | "od" | "te" | "kn" | "latin" | "other" (never switches the call)
    lang_request: str | None = None          # the caller asked for a language: "Telugu lo matladandi" -> "te"
    tokens: list[Token] = field(default_factory=list)

    def found(self) -> dict:
        out = {}
        for f in ("names", "job_card", "village", "start_date", "days"):
            v = getattr(self, f)
            if v:
                out[f] = v
        return out


# ---------------------------------------------------------------- helpers
def _is_name_token(t: Token) -> bool:
    k = t.key
    if len(t.surface) < 2 or k.isdigit() or k in {"/", "-", "."}:
        return False
    if not any(c.isalpha() for c in t.surface):
        return False
    if (k in STOPWORDS or word_value(k) is not None or k in ORDINAL_WORDS or _rel_of(k) or k in NAME_WORDS
            or _in(k, VILLAGE_WORDS) or k in YES_STRONG or k in NO_WORDS or _in(k, DAY_UNIT_WORDS)
            or k in CONJ or k in COPULA or k in POSSESSIVES or k in SELF_PRONOUNS or k in SENSITIVE
            or k in OFF_TOPIC or k in JOB_CARD_ANCHOR or k in CARD_WORDS or k in NUMBER_WORD
            or k in _INTERJECTIONS or _in(k, WEEK_UNIT_WORDS) or _in(k, MONTH_UNIT_WORDS) or k in LANG_WORDS
            or k in TO_PERSON or k in _ALSO or k in FROM_WORDS or k.endswith(NEG_ENDINGS)):
        return False
    if month_of(t) or weekday_of(t) is not None:
        return False
    return True


def _collect(tokens: list[Token], i: int, used: set[int], max_len: int = 3) -> list[int]:
    out: list[int] = []
    j = i
    while j < len(tokens) and len(out) < max_len and j not in used and _is_name_token(tokens[j]):
        if out and tokens[j].brk:  # "रमेश, सुनीता" is two people
            break
        out.append(j)
        j += 1
    return out


def _surface(tokens: list[Token], idxs: list[int]) -> str:
    return " ".join(tokens[i].surface for i in idxs)


def _person(tokens: list[Token], idxs: list[int]) -> str:
    """A name as said, without a Telugu/Kannada "to" glued on ("సునీతకు" -> "సునీత")."""
    words = [tokens[i].surface for i in idxs]
    last = words[-1]
    for suf in _DATIVE:
        if key(last).endswith(suf) and len(last) - len(suf) >= 3 and last[0] >= "ఀ":
            words[-1] = last[: -len(suf)].rstrip("‌")
            break
    return " ".join(words)


def _dative(tok: Token) -> bool:
    return tok.surface[:1] >= "ఀ" and tok.key.endswith(_DATIVE)


def _skip(tokens: list[Token], j: int, words: set[str]) -> int:
    while j < len(tokens) and tokens[j].key in words:
        j += 1
    return j


_LINK_SKIP = {"ka", "ki", "ke", "का", "की", "के", "hai", "है", "naam", "नाम", "ର", "ହେଉଛି", "ଅଟେ", "is", ":",
              "ନାମ", "ନାଂ", "ji", "जी"} | {key(w) for w in ("పేరు", "ಹೆಸರು", "అని", "ಅಂತ")}


# ---------------------------------------------------------------- job card
def _letters_of(t: Token) -> list[str] | None:
    k = t.key
    if k.isascii() and k.isalpha() and 1 <= len(k) <= 2:
        return list(k.upper())
    if k in LETTER_NAMES:
        return [LETTER_NAMES[k]]
    # greedy segmentation of joined letter names: "बीएच" -> B H
    out, i = [], 0
    names = sorted(LETTER_NAMES, key=len, reverse=True)
    while i < len(k):
        for nm in names:
            if not nm.isascii() and k.startswith(nm, i):
                out.append(LETTER_NAMES[nm])
                i += len(nm)
                break
        else:
            return None
    return out or None


def _date_or_duration_at(tokens: list[Token], j: int) -> bool:
    """v1.7.0: is the number starting at tokens[j] a date ("15 जनवरी", "15 तारीख़") or a duration ("14 दिन")? Then
    it is not part of the job card said just before it. STT drops the comma: "... बटा 112, पंद्रह जनवरी से" was read
    as the card BH-07-003-021-004/11215 and the start date was lost."""
    r = parse_number_at(tokens, j)
    if not r:
        return False
    k = j + r[1]
    if k >= len(tokens):
        return False
    nxt = tokens[k]
    if _in(nxt.key, DAY_UNIT_WORDS) or nxt.key in WEEK_UNIT_WORDS or nxt.key in MONTH_UNIT_WORDS:
        return True  # "14 दिन", "दो हफ़्ते"
    if 1 <= r[0] <= 31 and (nxt.key in DATE_WORDS or month_of(nxt) is not None):
        # "15 तारीख़", "15 जनवरी"; but not "17, ಜನವರಿ 15" (month first, as in Kannada): there the 17 ends the card
        if nxt.key in DATE_WORDS:
            return True
        after = parse_number_at(tokens, k + 1)
        if after is None:
            return True
        m = k + 1 + after[1]  # "15 ଜାନୁଆରୀରୁ 14 ଦିନ": the number after the month is a duration, so 15 is the date
        unit = m < len(tokens) and (_in(tokens[m].key, DAY_UNIT_WORDS) or tokens[m].key in WEEK_UNIT_WORDS
                                    or tokens[m].key in MONTH_UNIT_WORDS)
        return bool(unit) or not 1 <= after[0] <= 31
    return False


def parse_job_card(tokens: list[Token], start: int, used: set[int]) -> tuple[str | None, str | None, list[int]]:
    """Parse a job card number from tokens[start:]. Returns (canonical|None, heard_text, span)."""
    units: list[tuple[str, str, int]] = []
    j = start
    n_letters = 0
    while j < len(tokens):
        t = tokens[j]
        k = t.key
        if j in used:
            break
        if units and any(u[0] in "DW" for u in units) and _date_or_duration_at(tokens, j):
            break  # v1.7.0: the card has ended; a date or a duration follows
        if not units and k in JC_FILLER:
            j += 1
            continue
        if k in SLASH_WORDS:
            units.append(("S", "/", j))
        elif (units and any(u[0] == "S" for u in units) and not k.isdigit()
              and (k not in DIGIT_WORDS or (j + 1 < len(tokens) and tokens[j + 1].key in HUNDRED))
              and parse_number_at(tokens, j) is not None):
            # after the slash a family number can be said as a word: "थर्टी वन" (31), "इकतीस", "दो सौ पैंतालीस"
            value, n = parse_number_at(tokens, j)
            units.append(("D", str(value), j))
            for extra in range(1, n):
                units.append(("_", "", j + extra))
            j += n
            continue
        elif k in DASH_WORDS:
            units.append(("-", "-", j))
        elif k.isdigit():
            units.append(("D", k, j))
        elif k in DIGIT_WORDS and (units or True) and n_letters != 1:
            units.append(("W", DIGIT_WORDS[k], j))
        else:
            letters = None
            if not any(u[0] in "DW" for u in units):
                if k.upper() in STATE_CODES and n_letters == 0:
                    letters = list(k.upper())
                elif k not in STOPWORDS and k not in CONJ:
                    letters = _letters_of(t)
            if letters and n_letters + len(letters) <= 2:
                for L in letters:
                    units.append(("L", L, j))
                n_letters += len(letters)
            elif units and k in JC_FILLER and j + 1 < len(tokens) and tokens[j + 1].key.isdigit():
                pass  # "... hai 245" style filler inside the number
            else:
                break
        j += 1
    span = sorted({u[2] for u in units})
    if not units:
        return None, None, []
    heard = " ".join(tokens[i].surface for i in range(span[0], span[-1] + 1))
    letters = "".join(u[1] for u in units if u[0] == "L")
    groups: list[str] = []
    family: list[str] = []
    cur = ""
    after_slash = False

    def flush():
        nonlocal cur
        if cur:
            (family if after_slash else groups).append(cur)
            cur = ""

    for typ, val, _ in units:
        if typ in ("L", "_"):
            continue
        if typ == "D":
            flush()
            (family if after_slash else groups).append(val)
        elif typ == "W":
            cur += val
        elif typ == "-":
            flush()
        elif typ == "S":
            flush()
            after_slash = True
    flush()
    if len(groups) == 1 and len(groups[0]) >= 11:
        g = groups[0]
        parts = [g[0:2], g[2:5], g[5:8], g[8:11]]
        rest = g[11:]
        groups = parts
        if rest and not family:
            family = [rest]
    if not family and len(groups) == 5:
        family = [groups.pop()]
    fam = "".join(family)
    if len(letters) != 2 or not groups:
        return None, heard, span
    canonical = letters + "-" + "-".join(groups) + (f"/{fam}" if fam else "")
    return canonical, heard, span


def _find_job_card(tokens: list[Token], target: str | None, used: set[int]):
    for i, t in enumerate(tokens):
        if t.key in JOB_CARD_ANCHOR or (t.key in CARD_WORDS and i + 1 < len(tokens)
                                        and tokens[i + 1].key in NUMBER_WORD):
            j = i + 1
            if j < len(tokens) and tokens[j].key in CARD_WORDS:
                j += 1
            jc, heard, span = parse_job_card(tokens, j, used)
            return jc, heard, ([i] + span) if span else [i]
    if target == "job_card":
        for i, t in enumerate(tokens):
            if t.key.isdigit() or _letters_of(t) or t.key in DIGIT_WORDS:
                jc, heard, span = parse_job_card(tokens, i, used)
                if span:
                    return jc, heard, span
    return None, None, []


# ---------------------------------------------------------------- names & village
def _find_names(tokens: list[Token], used: set[int]) -> tuple[list[dict], set[int]]:
    names: list[dict] = []
    taken: set[int] = set()

    def add(idxs: list[int], rel: str | None):
        if not idxs:
            return
        nm = _person(tokens, idxs)
        if any(x["name"] == nm for x in names):
            return
        names.append({"name": nm, "rel": rel})
        taken.update(idxs)

    n = len(tokens)
    for i, t in enumerate(tokens):
        k = t.key
        if i in used or i in taken:
            continue
        # "mera naam Ramesh hai" / "पत्नी का नाम सुनीता"
        if k in NAME_WORDS:
            back = [tokens[b].key for b in range(max(0, i - 3), i)]
            if any(_in(b, VILLAGE_WORDS) for b in back):
                continue
            rel = next((_rel_of(b) for b in reversed(back) if _rel_of(b)), None)
            j = _skip(tokens, i + 1, _LINK_SKIP)
            add(_collect(tokens, j, used | taken), rel)
        # "main Ramesh hoon", "हम रमेश बानी", "ମୁଁ ରମେଶ"
        elif k in SELF_PRONOUNS:
            j = i + 1
            idxs = _collect(tokens, j, used | taken)
            if not idxs:
                continue
            nxt = tokens[idxs[-1] + 1].key if idxs[-1] + 1 < n else None
            # "मैं सीता देवी, जॉब कार्ड ..." (but not "मैं रामपुर, बिहार से बोल रहा हूँ")
            pause = nxt is not None and tokens[idxs[-1] + 1].brk and not any(
                tokens[x].key in FROM_WORDS for x in range(idxs[-1] + 1, min(n, idxs[-1] + 4)))
            if nxt is None or nxt in COPULA or nxt in SPEAKING or nxt in CONJ or nxt in {"ji", "जी"} or pause:
                add(idxs, None)
            elif k in SELF_NO_COPULA and nxt not in FROM_WORDS and not _in(nxt, VILLAGE_WORDS):
                add(idxs, None)  # "నేను రమేష్, నాకు పని కావాలి": no "hoon" in Telugu or Kannada
        # "Ramesh bol raha hoon"
        elif k in SPEAKING and i > 0:
            idxs = []
            b = i - 1
            while b >= 0 and len(idxs) < 2 and b not in used and _is_name_token(tokens[b]):
                idxs.insert(0, b)
                if tokens[b].brk:
                    b -= 1
                    break
                b -= 1
            if idxs and (b < 0 or tokens[b].key in SELF_PRONOUNS or tokens[b].key in FROM_WORDS):
                add(idxs, None)
        # "meri patni Sunita", "बेटा राजू", "నా భార్య పేరు సునీత", "ನನ್ನ ಹೆಂಡತಿಯ ಹೆಸರು ಸುನೀತಾ"
        elif _rel_of(k):
            j = _skip(tokens, i + 1, {"ka", "ki", "ke", "का", "की", "के", "naam", "नाम", "ର", "ନାମ"} | _LINK_SKIP)
            add(_collect(tokens, j, used | taken, max_len=2), _rel_of(k))
        # "mujhe aur Sunita ko"
        elif k in CONJ and i > 0:
            idxs = _collect(tokens, i + 1, used | taken, max_len=2)
            if idxs:
                after = tokens[idxs[-1] + 1].key if idxs[-1] + 1 < n else None
                before = tokens[i - 1].key
                prev_is_person = before in TO_PERSON or ((i - 1) in taken)
                if prev_is_person and (after in _TO or after is None or after in CONJ or _dative(tokens[idxs[-1]])):
                    add(idxs, None)
    return names, taken


def _find_village(tokens: list[Token], used: set[int]) -> tuple[str | None, list[int]]:
    n = len(tokens)
    for i, t in enumerate(tokens):
        if i in used:
            continue
        if _in(t.key, VILLAGE_WORDS):
            # "gaon Rampur", "गाँव का नाम रामपुर है"
            j = _skip(tokens, i + 1, _LINK_SKIP)
            idxs = _collect(tokens, j, used)
            if idxs:
                return _surface(tokens, idxs), [i] + idxs
            # "Rampur gaon"
            b = i - 1
            idxs = []
            while b >= 0 and len(idxs) < 3 and b not in used and _is_name_token(tokens[b]):
                idxs.insert(0, b)
                b -= 1
            if idxs:
                return _surface(tokens, idxs), idxs + [i]
    for i, t in enumerate(tokens):
        # "Rampur se hoon", "रामपुर का रहने वाला"
        if t.key in FROM_WORDS or t.key in {"ka", "का", "ke", "के"}:
            nxt = tokens[i + 1].key if i + 1 < n else None
            j = i + 1
            while j < n and j in used:  # skip a name already taken: "रामपुर से रमेश बोल रहा हूँ"
                j += 1
            after = tokens[j].key if j < n else None
            ok_after = after is None or after in COPULA or after in SPEAKING or after in {"rehne", "रहने"}
            if t.key in FROM_WORDS and not ok_after:
                continue
            if t.key not in FROM_WORDS and nxt not in {"rehne", "रहने", "rahne"}:
                continue
            b = i - 1
            idxs = []
            while b >= 0 and len(idxs) < 3 and b not in used and _is_name_token(tokens[b]):
                idxs.insert(0, b)
                b -= 1
            if idxs:
                return _surface(tokens, idxs), idxs
    return None, []


def _content_chunks(tokens: list[Token], used: set[int]) -> list[list[int]]:
    """Runs of name-like tokens not used by any other field, split at conjunctions."""
    chunks, cur = [], []
    for i, t in enumerate(tokens):
        if i not in used and _is_name_token(t):
            if cur and t.brk:
                chunks.append(cur)
                cur = []
            cur.append(i)
        else:
            if cur:
                chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return chunks


# ---------------------------------------------------------------- days
def has_conflicting_durations(text: str) -> bool:
    tokens = tokenize(text)
    first, span = _find_days(tokens, set(), None)
    used = set(span)
    while span:
        days, span = _find_days(tokens, used, None)
        if span and days != first:
            return True
        used.update(span)
    return False


def durations_in(text: str, target: str | None = None) -> set[int]:
    """v1.7.0: every duration said in this answer ("14 दिन", "दो हफ़्ते"; when the question was "how many days?",
    a bare number too). An LLM's reading of the days must be one of these: a number nobody said (the 15 of
    "15 जनवरी", or a number copied from the LLM's instructions) never becomes the duration."""
    tokens = tokenize(text)
    used: set[int] = set()
    out: set[int] = set()
    while True:
        days, span = _find_days(tokens, used, None)
        if not span:
            break
        out.add(days)
        used.update(span)
    if target == "days":
        i = 0
        while i < len(tokens):
            r = parse_number_at(tokens, i) if i not in used else None
            if r:
                out.add(r[0])
                i += r[1]
            else:
                i += 1
    return out


def _find_days(tokens: list[Token], used: set[int], target: str | None) -> tuple[int | None, list[int]]:
    n = len(tokens)
    for i in range(n):
        if i in used:
            continue
        r = parse_number_at(tokens, i)
        if not r:
            continue
        val, consumed = r
        j = i + consumed
        if any(x in used for x in range(i, j)):
            continue
        if j < n and _in(tokens[j].key, DAY_UNIT_WORDS):
            return val, list(range(i, j + 1))
        if j < n and tokens[j].key in WEEK_UNIT_WORDS:
            return val * 7, list(range(i, j + 1))
        if j < n and tokens[j].key in MONTH_UNIT_WORDS and val <= 4:
            return val * 30, list(range(i, j + 1))
    if target == "days":
        for i in range(n):
            if i in used:
                continue
            r = parse_number_at(tokens, i)
            if r:
                return r[0], list(range(i, i + r[1]))
    return None, []


# ---------------------------------------------------------------- flags
def classify_yes_no(tokens: list[Token]) -> str | None:
    keys = [t.key for t in tokens]
    for i, k in enumerate(keys):
        if any(tuple(keys[i:i + len(p)]) == p for p in REFUSE_PHRASES):
            return "no"  # "रहने दो", "cancel", "ବାଦ୍ ଦିଅ", "వదిలేయండి", "ಬಿಟ್ಟುಬಿಡಿ": a polite no
        if any(tuple(keys[i:i + len(p)]) == p for p in GOT_PHRASES):
            nxt = keys[i + 2] if i + 2 < len(keys) else None
            return "no" if nxt in NO_WORDS else "yes"  # "मिल गया" (got it)
        if k in YES_STRONG:
            nxt = keys[i + 1] if i + 1 < len(keys) else None
            if nxt in NO_WORDS and k not in {"haan", "हां", "हा", "ha", "han", "haa", "ହଂ"}:
                return "no"
            return "yes"
        if k in NO_WORDS or (k.endswith(NEG_ENDINGS) and k[:1] >= "ఀ"):
            return "no"  # "దొరకలేదు" (didn't get), "ಸಿಕ್ಕಿಲ್ಲ" (didn't get), "ಮಾಡಬೇಡಿ" (don't)
    if any(k in YES_WEAK for k in keys):
        return "yes"
    return None


def _phrase_positions(keys: list[str], phrases: list[tuple[str, ...]]) -> set[int]:
    out: set[int] = set()
    for i in range(len(keys)):
        for p in phrases:
            if tuple(keys[i:i + len(p)]) == p:
                out.update(range(i, i + len(p)))
    return out


# Words that add nothing to a "say again" or "I didn't understand": "फिर से बोलिए ना", "समझ नहीं आया जी".
_SOFTENERS = {key(w) for w in (
    "जी", "ji", "ना", "na", "naa", "please", "plz", "pls", "ज़रा", "जरा", "zara", "jara", "थोड़ा", "thoda", "आप", "aap",
    "आपने", "एक", "बार", "baar", "sir", "सर", "madam", "मैडम", "भैया", "दीदी", "bhaiya", "didi", "मुझे", "mujhe",
    "हमको", "hamko", "हमें", "हम", "मैं", "main", "आया", "आयी", "आई", "aaya", "aya", "aayi", "रहा", "रही", "है",
    "hai", "कि", "ki", "क्या", "kya", "దయచేసి", "అండి", "నాకు", "ಸ್ವಲ್ಪ", "ದಯವಿಟ್ಟು", "ನನಗೆ", "ರೀ",
    "ଟିକେ", "ଦୟାକରି", "ମୋତେ", "ମୁଁ", "ଆଜ୍ଞା")}


def _confusion(tokens: list[Token]) -> tuple[bool, str | None, bool]:
    """'समझ नहीं आया', 'पता नहीं', 'అర్థం కాలేదు', 'ಗೊತ್ತಿಲ್ಲ', 'ଜାଣିନି': (confused, yes/no of the rest, nothing else
    said). A real answer around it still counts: 'काम नहीं मिला, पता नहीं क्यों' is a no."""
    keys = [t.key for t in tokens]
    hit = _phrase_positions(keys, CONFUSED_PHRASES)
    if not hit:
        return False, classify_yes_no(tokens), False
    rest = [t for i, t in enumerate(tokens) if i not in hit]
    content = [t for t in rest if t.key not in _SOFTENERS and t.key not in YES_STRONG and t.key not in YES_WEAK
               and t.key not in NO_WORDS]
    if not content:
        return True, None, True  # "नहीं, समझ नहीं आया", "हाँ, पता नहीं": confusion, not an answer
    yn = classify_yes_no(rest)
    return (yn is None), yn, False


def _repeat(tokens: list[Token]) -> bool:
    """'फिर से बोलिए', 'दोबारा', 'मళ్ళీ చెప్పండి', 'ಮತ್ತೆ ಹೇಳಿ', 'ପୁଣି କୁହନ୍ତୁ', or a bare 'क्या?' / 'ఏమిటి?'.
    'फिर से काम चाहिए' (work again) is not one: everything else said must be a verb of saying or a softener."""
    keys = [t.key for t in tokens]
    if len(keys) == 1 and keys[0] in REPEAT_ALONE:
        return True
    hit = _phrase_positions(keys, REPEAT_PHRASES)
    if not hit:
        return False
    rest = [k for i, k in enumerate(keys) if i not in hit]
    return all(k in SAY_VERBS or k in _SOFTENERS for k in rest)


def _work_and_wages(tokens: list[Token]) -> tuple[bool, bool, str | None]:
    """'काम मिला पर पैसा नहीं मिला' -> (work_no_pay=True, pay_no=True, 'yes'): the work came, the wages didn't.
    Returns (work_no_pay, pay_no, yes/no for the work) or (False, False, None) when no money is mentioned."""
    keys = [t.key for t in tokens]
    money = [i for i, k in enumerate(keys) if k in MONEY_WORDS]
    if not money:
        return False, False, None
    m0 = money[0]
    work = [i for i, k in enumerate(keys) if k in WORK_WORDS]
    if work:
        w0 = work[0]
        work_part, money_part = (tokens[w0:m0], tokens[m0:]) if w0 < m0 else (tokens[w0:], tokens[m0:w0])
    else:
        work_part, money_part = tokens[:m0], tokens[m0:]
    wy, my = classify_yes_no(work_part), classify_yes_no(money_part)
    if wy == "yes" and my == "no":
        return True, True, "yes"
    return False, my == "no", wy


def _refused(keys: list[str]) -> bool:
    """v1.6.0: 'पंचायत ने आवेदन नहीं लिया', 'मुखिया ने मना कर दिया', 'पावती नहीं दी', 'అర్జీ తీసుకోలేదు',
    'ರಸೀದಿ ಕೊಡಲಿಲ್ಲ', 'ଆବେଦନ ନେଲେ ନାହିଁ': the panchayat would not take the application or give a dated receipt.
    'काम देने से मना कर दिया' (no work) and 'आवेदन ले लिया पर काम नहीं दिया' are not refusals."""
    objs = [i for i, k in enumerate(keys) if _in(k, APP_OBJECT)]
    work = [i for i, k in enumerate(keys) if k in WORK_WORDS or k in MONEY_WORDS]
    if any(_in(k, REFUSE_WORDS) for k in keys):
        if objs:
            return True
        if any(_in(k, AUTHORITY) for k in keys) and not work:
            return True
    for i in objs:
        after = keys[i + 1: i + 4]
        cut = next((j for j, k in enumerate(after) if k in WORK_WORDS or k in MONEY_WORDS), len(after))
        after = after[:cut]
        if any(_in(k, NEG_TAKE) for k in after):
            return True
        if any(k in TAKE_VERBS for k in after) and any(k in NOT_WORDS for k in after):
            return True
    return False


def _holder(k: str) -> tuple[str | None, bool]:
    """The role of a holder word, and whether it carried a locative ending ("పంచాయతీలో", "ಪಂಚಾಯಿತಿಯಲ್ಲಿ", "ପଞ୍ଚାୟତରେ")."""
    if k in HOLDER_ROLE:
        return HOLDER_ROLE[k], k.endswith(("లో", "ಲ್ಲಿ", "ରେ"))
    for b in stems(k):
        if b in HOLDER_ROLE:
            return HOLDER_ROLE[b], k.endswith(("లో", "ಲ್ಲಿ", "ରେ"))
    return None, False


def _card_held(keys: list[str], target: str | None) -> str | None:
    """v1.6.0 item 7: 'कार्ड मुखिया जी के पास है', 'जॉब कार्ड पंचायत में जमा है', 'mukhiya ne card rakh liya',
    'मुखिया ने कार्ड नहीं दिया', 'కార్డు సర్పంచ్ దగ్గర ఉంది', 'జాబ్ కార్డు పంచాయతీలో ఉంది', 'ಕಾರ್ಡ್ ಅಧ್ಯಕ್ಷರ ಬಳಿ ಇದೆ',
    'ಕಾರ್ಡ್ ಪಂಚಾಯಿತಿಯಲ್ಲಿ ಇದೆ', 'କାର୍ଡ ସରପଞ୍ଚଙ୍କ ପାଖରେ ଅଛି': the job card is with the panchayat (or a mate,
    contractor ...). Returns who holds it: "head", "panchayat", "staff" or "other". Needs the card named (or the job
    card question asked) and someone who holds it; 'मुखिया के पास नहीं है' (not with the mukhiya) is not this."""
    if target != "job_card" and not any(_in(k, CARD_WORDS) or k in _JC_ANCHOR for k in keys):
        return None
    role, at = None, None
    for i, k in enumerate(keys):
        r, _ = _holder(k)
        if r:
            role, at = r, i
            break
    if role is None:
        return None
    n = len(keys)
    for i, k in enumerate(keys):
        after = keys[i + 1: i + 3]
        if k in HELD_AT and not any(w in HELD_NOT for w in after):
            return role
        if k in HELD_VERBS and not any(w in HELD_NOT for w in keys[max(0, i - 1): i + 2]):
            return role
    _, loc = _holder(keys[at])
    nxt = keys[at + 1: at + 4]
    if (loc or (nxt and nxt[0] in IN_WORDS)) and any(w in IS_WORDS for w in nxt) and not any(w in HELD_NOT for w in nxt):
        return role  # "पंचायत में है", "పంచాయతీలో ఉంది"
    # "मुखिया ने कार्ड नहीं दिया / वापस नहीं किया", "సర్పంచ్ కార్డు ఇవ్వలేదు": the holder won't give it back
    if any(_in(k, NEG_TAKE) for k in keys[at + 1:]):
        return role
    rest = keys[at + 1:]
    if any(k in TAKE_VERBS or k in RETURN_VERBS for k in rest) and any(k in NOT_WORDS for k in rest):
        return role
    # "कार्ड मुखिया को दे दिया", "మేము సర్పంచ్కి ఇచ్చాము": given to the holder
    if at + 1 < n and keys[at + 1] in {"को", "ko"} and any(k in {"दे", "दिया", "दी", "de", "diya", "di"} for k in rest):
        return role
    return None


def _has_phrase(keys: list[str], phrase: tuple[str, ...]) -> bool:
    L = len(phrase)
    return any(tuple(keys[i:i + L]) == phrase for i in range(len(keys) - L + 1))


def _delete_request(keys: list[str]) -> bool:
    for i, k in enumerate(keys):
        if k in DELETE_OBJECT:
            window = keys[max(0, i - 3): i + 4]
            if any(w in DELETE_VERB for w in window):
                return True
    return False


def _stop_calls(keys: list[str]) -> bool:
    """'call mat karo', 'phone band karo', 'call nahi chahiye', 'ଫୋନ୍ କରନ୍ତୁ ନାହିଁ'."""
    for i, k in enumerate(keys):
        if k in STOP_OBJECT:
            window = keys[i + 1: i + 4]
            if any(w in STOP_FIRM for w in window):
                return True
            if any(w in STOP_SOFT for w in window) and any(w in STOP_VERB for w in window):
                return True
    return False


def _lang_word(k: str) -> str | None:
    if k in LANG_WORDS:
        return LANG_WORDS[k]
    for b in stems(k):
        if b in LANG_WORDS:
            return LANG_WORDS[b]
    return None


def lang_request(tokens: list[Token]) -> str | None:
    """'Telugu lo matladandi', 'తెలుగులో మాట్లాడండి', 'ಕನ್ನಡದಲ್ಲಿ ಮಾತಾಡಿ', 'हिंदी में बोलिए', 'ଓଡ଼ିଆରେ କୁହନ୍ତୁ',
    or just 'Kannada' / 'Telugu please': the caller asks for a language. A language word inside a longer
    answer ("मेरा गाँव कन्नड़ है") is not a request."""
    keys = [t.key for t in tokens]
    for i, k in enumerate(keys):
        code = _lang_word(k)
        if not code:
            continue
        glued = k not in LANG_WORDS  # "తెలుగులో", "ಕನ್ನಡದಲ್ಲಿ", "ଓଡ଼ିଆରେ"
        near = keys[max(0, i - 1): i + 3]
        if (glued or len(keys) <= 3 or any(w in LANG_IN for w in near)) and (
                len(keys) <= 3 or any(w in LANG_VERBS for w in keys)):
            return code
    return None


# ---------------------------------------------------------------- main entry
def extract(text: str, today: date, target: str | None = None) -> Extraction:
    tokens = tokenize(text)
    keys = [t.key for t in tokens]
    ex = Extraction(tokens=tokens)
    ex.script_lang = detect_script_language(text)
    ex.lang_request = lang_request(tokens)
    ex.confused, ex.yes_no, ex.confused_only = _confusion(tokens)
    if _repeat(tokens):  # "फिर से बोलिए ना": the "ना" is a softener here, not a no
        ex.repeat, ex.confused, ex.yes_no, ex.confused_only = True, False, None, False
    ex.work_said = any(k in WORK_WORDS for k in keys)
    if not ex.confused and not ex.repeat:
        ex.work_no_pay, ex.pay_no, work_yn = _work_and_wages(tokens)
        if ex.work_no_pay:
            ex.yes_no = "yes"  # the work came; the wages are a separate complaint
        elif work_yn == "no":
            ex.yes_no = "no"
    ex.nothing_wrong = any(_has_phrase(keys, p) for p in NOTHING_PHRASES)
    ex.delete_request = _delete_request(keys)
    ex.stop_calls = _stop_calls(keys)
    ex.refused = not ex.repeat and _refused(keys)
    ex.card_held = None if (ex.repeat or ex.confused_only) else _card_held(keys, target)
    ex.sensitive = any(k in SENSITIVE for k in keys)
    ex.off_topic = any(k in OFF_TOPIC for k in keys)
    for f, words in FIELD_MENTIONS.items():
        if any(_in(k, words) for k in keys):
            ex.mentions.add(f)
    if any(month_of(t) or weekday_of(t) is not None for t in tokens):
        ex.mentions.add("start_date")
    if ex.sensitive or ex.delete_request:
        return ex
    if ex.repeat or ex.confused_only:
        # v1.5.0: "फिर से बोलिए" at the village question was the village "फिर", and "समझ नहीं आया" at the name
        # question the names "समझ" and "आया". These words hold no name, village, date or number.
        return ex

    # the words of "पता नहीं" / "फिर से" around a real answer are never part of it ("पता नहीं, रामपुर" is Rampur)
    used: set[int] = set(_phrase_positions(keys, CONFUSED_PHRASES)) | set(_phrase_positions(keys, REPEAT_PHRASES))

    jc, heard, span = _find_job_card(tokens, target, used)
    if span:
        used.update(span)
        ex.job_card, ex.job_card_heard = jc, heard

    hit: DateHit | None = find_date(tokens, today, skip=used)
    if hit is None and target == "start_date":
        hit = find_bare_day(tokens, today)
    if hit:
        ex.start_date, ex.start_date_kind = hit.value, hit.kind
        used.update(range(hit.start, hit.end))

    days, dspan = _find_days(tokens, used, target)
    if days is not None:
        ex.days = days
        used.update(dspan)

    names, nspan = _find_names(tokens, used)
    if names:
        ex.names = names
        used.update(nspan)
        ex.names_append = any(k in _ALSO for k in keys) and all(x["rel"] for x in names)

    village, vspan = _find_village(tokens, used)
    if village:
        ex.village = village
        used.update(vspan)

    chunks = _content_chunks(tokens, used)
    if target == "village" and not ex.village and chunks:
        ex.village = _surface(tokens, chunks[0][:3])
    if target == "names" and not ex.names and chunks:
        ex.names = [{"name": _person(tokens, c[:3]), "rel": None} for c in chunks]
        ex.names_append = any(k in _ALSO for k in keys)
    elif target == "names" and ex.names:
        listed = set(nspan)  # "मेरा नाम रमेश, सुनीता": more names after a comma
        for c in chunks:
            if tokens[c[0]].brk and c[0] - 1 in listed:
                nm = _person(tokens, c[:3])
                if all(x["name"] != nm for x in ex.names):
                    ex.names.append({"name": nm, "rel": None})
                listed.update(c)
    return ex
