"""The voice call, as a state machine.

Request call:  CONSENT -> REQUEST -> (ASK field)* -> READBACK -> [WHICH_WRONG -> ASK -> FIELD_CONFIRM ->
               ANYTHING_ELSE]* -> [PAUSE_OFFER] -> proof (SHARE) -> deadline -> end
Check-in call: CHECKIN_ASK -> [CHECKIN_DAYS] -> end
               due date, no work: GRIEVANCE_OFFER ("shall we prepare the allowance application and a complaint
               letter?") -> only on "yes": both drafted, the complaint via the union -> end. No, silence,
               unclear twice or a hang-up: nothing is prepared or sent.
               7 working days / 15 days after the complaint ("enquiry" / "resolve"): CHECKIN_ASK -> end
               (15 days and still nothing: a drafted letter to the district level); wages: CHECKIN_ASK -> end
Any time:      "mera data hatao" -> DELETE_CONFIRM -> delete on "haan"; otherwise back to where the call was
               "ab call mat karo" (check-in calls) -> no more check-in calls for this receipt
               "Telugu lo matladandi" / "हिंदी में बोलिए" -> the call goes on in that language

Language: a call stays in the language it started in (Hindi, Odia, Telugu or Kannada). What the recogniser
guesses, or the script a transcript comes back in, never changes it; only the caller asking for a language or
the helper's language menu does.

Every turn returns the agent's lines plus what the screen should show. The screen is only
for helpers and demos; everything can be done by voice.
"""
from __future__ import annotations

import logging
import re
import uuid
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Any, Callable

from . import prompts as P
from . import rules
from .nlu.extract import Extraction, extract, durations_in, has_conflicting_durations
from .nlu.lexicon import CONSENT_IDENTITY_QUESTIONS, EXACT_AFFIRMATIONS, HEARING_CHECKS, WORK_REQUEST_ONLY
from .nlu.normalize import tokenize
from .nlu.translit import is_latin, to_roman

log = logging.getLogger("kkr.dialogue")

FIELDS = ["names", "job_card", "village", "start_date", "days"]
# states of the job cards in the tap-to-send sample requests
SAMPLE_STATE = {"hi": "Bihar", "od": "Odisha", "te": "Andhra Pradesh", "kn": "Karnataka"}
# languages Sarvam may report that the app handles (Bhojpuri, Magahi, Maithili, Hinglish come in as hi/en/mai)
SARVAM_LANG = {"hi-IN": "hi", "en-IN": "hi", "mai-IN": "hi", "od-IN": "od", "te-IN": "te", "kn-IN": "kn"}


def _date_words(d: date, lang: str) -> dict:
    return {"d": d.day, "month": P.MONTHS[lang][d.month - 1], "month_en": P.EN_MONTHS[d.month - 1]}


# Tap-to-send samples per language. "{d} {month}" is filled with a date outside any farm pause.
# Telugu and Kannada samples: NATIVE REVIEW NEEDED (docs/native-review-te-kn.md).
SAMPLES: dict[str, dict] = {
    "hi": {
        "yes": {"text": "हाँ", "en": "yes"}, "no": {"text": "ना", "en": "no"},
        "request": [
            {"text": "मैं रमेश हूँ, मेरा जॉब कार्ड नंबर BH 05 002 014 001 बटा 245 है। मुझे और मेरी पत्नी सुनीता को "
                     "{d} {month} से 14 दिन काम चाहिए।", "en": "full request (Hindi)"},
            {"text": "Main Ramesh hoon, job card BH 05 002 014 001 slash 245, gaon Rampur, {d} {month_en} se chaudah "
                     "din kaam chahiye.", "en": "full request (Hinglish)"},
            {"text": "हमार नाम रमेश ह, हमरा के काम चाहीं", "en": "Bhojpuri, partial"},
        ],
        "names": [{"text": "मैं रमेश हूँ", "en": "I am Ramesh"}, {"text": "रमेश और सुनीता", "en": "two names"}],
        "job_card": [{"text": "BH 05 002 014 001 बटा 245", "en": "job card"}, {"text": "पता नहीं", "en": "don't know"}],
        "village": [{"text": "रामपुर", "en": "Rampur"}],
        "date": {"text": "{d} {month} से", "en": "a date"},
        "next_monday": {"text": "अगले सोमवार से", "en": "next Monday"},
        "days": [{"text": "14 दिन", "en": "14 days"}, {"text": "पंद्रह", "en": "fifteen"}],
        "no_days": {"text": "ना, पंद्रह दिन", "en": "no, 15 days"},
        "which": [{"text": "दिन गलत है", "en": "days are wrong"}, {"text": "गाँव गलत है", "en": "village is wrong"},
                  {"text": "कुछ नहीं", "en": "nothing"}],
        "worked": {"text": "10 दिन", "en": "10 days"},
        "refused": {"text": "पंचायत ने आवेदन नहीं लिया", "en": "panchayat refused it"},
    },
    "od": {
        "yes": {"text": "ହଁ", "en": "yes"}, "no": {"text": "ନା", "en": "no"},
        "request": [
            {"text": "ମୋ ନାମ ରମେଶ, ଜବ୍ କାର୍ଡ ନମ୍ବର OR 12 004 019 003 ସ୍ଲାସ 56, ମୋ ସ୍ତ୍ରୀ ସୁନୀତା, {d} {month} ରୁ 14 ଦିନ "
                     "କାମ ଦରକାର।", "en": "full request (Odia)"},
            {"text": "ମୁଁ ରମେଶ, ମୋତେ କାମ ଦରକାର", "en": "Odia, partial"},
        ],
        "names": [{"text": "ମୁଁ ରମେଶ", "en": "I am Ramesh"}, {"text": "ରମେଶ ଓ ସୁନୀତା", "en": "two names"}],
        "job_card": [{"text": "OR 12 004 019 003 ସ୍ଲାସ 56", "en": "job card"}, {"text": "ଜାଣି ନାହିଁ", "en": "don't know"}],
        "village": [{"text": "ରାମପୁର", "en": "Rampur"}],
        "date": {"text": "{d} {month} ରୁ", "en": "a date"},
        "next_monday": {"text": "ଆସନ୍ତା ସୋମବାରରୁ", "en": "next Monday"},
        "days": [{"text": "14 ଦିନ", "en": "14 days"}, {"text": "ପନ୍ଦର", "en": "fifteen"}],
        "no_days": {"text": "ନା, 15 ଦିନ", "en": "no, 15 days"},
        "which": [{"text": "ଦିନ ଭୁଲ୍", "en": "days are wrong"}, {"text": "ଗାଁ ଭୁଲ୍", "en": "village is wrong"},
                  {"text": "କିଛି ନାହିଁ", "en": "nothing"}],
        "worked": {"text": "10 ଦିନ", "en": "10 days"},
        "refused": {"text": "ପଞ୍ଚାୟତ ଆବେଦନ ନେଲେ ନାହିଁ", "en": "panchayat refused it"},
    },
    "te": {
        "yes": {"text": "అవును", "en": "yes"}, "no": {"text": "లేదు", "en": "no"},
        "request": [
            {"text": "నా పేరు రమేష్, నా భార్య సునీత కూడా. జాబ్ కార్డు నంబర్ AP 03 021 007 015 స్లాష్ 428. మా ఊరు "
                     "రామాపురం. {d} {month} నుండి 14 రోజులు పని కావాలి.", "en": "full request (Telugu)"},
            {"text": "నేను రమేష్, నాకు పని కావాలి", "en": "Telugu, partial"},
        ],
        "names": [{"text": "నేను రమేష్", "en": "I am Ramesh"}, {"text": "రమేష్, సునీత", "en": "two names"}],
        "job_card": [{"text": "AP 03 021 007 015 స్లాష్ 428", "en": "job card"},
                     {"text": "తెలియదు", "en": "don't know"}],
        "village": [{"text": "రామాపురం", "en": "Ramapuram"}],
        "date": {"text": "{d} {month} నుండి", "en": "a date"},
        "next_monday": {"text": "వచ్చే సోమవారం నుండి", "en": "next Monday"},
        "days": [{"text": "14 రోజులు", "en": "14 days"}, {"text": "పదిహేను", "en": "fifteen"}],
        "no_days": {"text": "కాదు, 15 రోజులు", "en": "no, 15 days"},
        "which": [{"text": "రోజులు తప్పు", "en": "days are wrong"}, {"text": "ఊరు తప్పు", "en": "village is wrong"},
                  {"text": "ఏమీ లేదు", "en": "nothing"}],
        "worked": {"text": "10 రోజులు", "en": "10 days"},
        "refused": {"text": "పంచాయతీలో అర్జీ తీసుకోలేదు", "en": "panchayat refused it"},
    },
    "kn": {
        "yes": {"text": "ಹೌದು", "en": "yes"}, "no": {"text": "ಇಲ್ಲ", "en": "no"},
        "request": [
            {"text": "ನನ್ನ ಹೆಸರು ರಮೇಶ್, ನನ್ನ ಹೆಂಡತಿ ಸುನೀತಾ ಕೂಡ. ಜಾಬ್ ಕಾರ್ಡ್ ಸಂಖ್ಯೆ KN 05 012 004 008 ಸ್ಲ್ಯಾಶ್ 317. "
                     "ನಮ್ಮ ಊರು ರಾಮಪುರ. {month} {d}ರಿಂದ 14 ದಿನ ಕೆಲಸ ಬೇಕು.", "en": "full request (Kannada)"},
            {"text": "ನಾನು ರಮೇಶ್, ನನಗೆ ಕೆಲಸ ಬೇಕು", "en": "Kannada, partial"},
        ],
        "names": [{"text": "ನಾನು ರಮೇಶ್", "en": "I am Ramesh"}, {"text": "ರಮೇಶ್ ಮತ್ತು ಸುನೀತಾ", "en": "two names"}],
        "job_card": [{"text": "KN 05 012 004 008 ಸ್ಲ್ಯಾಶ್ 317", "en": "job card"},
                     {"text": "ಗೊತ್ತಿಲ್ಲ", "en": "don't know"}],
        "village": [{"text": "ರಾಮಪುರ", "en": "Ramapura"}],
        "date": {"text": "{month} {d}ರಿಂದ", "en": "a date"},
        "next_monday": {"text": "ಮುಂದಿನ ಸೋಮವಾರದಿಂದ", "en": "next Monday"},
        "days": [{"text": "14 ದಿನ", "en": "14 days"}, {"text": "ಹದಿನೈದು", "en": "fifteen"}],
        "no_days": {"text": "ಇಲ್ಲ, 15 ದಿನ", "en": "no, 15 days"},
        "which": [{"text": "ದಿನ ತಪ್ಪು", "en": "days are wrong"}, {"text": "ಊರು ತಪ್ಪು", "en": "village is wrong"},
                  {"text": "ಏನೂ ಇಲ್ಲ", "en": "nothing"}],
        "worked": {"text": "10 ದಿನ", "en": "10 days"},
        "refused": {"text": "ಪಂಚಾಯಿತಿ ಅರ್ಜಿ ತೆಗೆದುಕೊಳ್ಳಲಿಲ್ಲ", "en": "panchayat refused it"},
    },
}


@dataclass
class Services:
    now: Callable[[], datetime]
    settings: Callable[[], dict]
    next_receipt_id: Callable[[], str]
    save_request: Callable[[dict], dict | None]    # a new receipt; the app also seals it (seal.py)
    update_request: Callable[[str, dict], None]
    get_request: Callable[[str], dict | None]
    add_checkin: Callable[[str, dict, dict | None], dict | None]  # one answer + new status, in one step
    update_case: Callable[[str, dict, str], dict | None]          # complaint dates and steps (sealed)
    delete_phone_data: Callable[[str], int]
    add_sms: Callable[[str, str, str], dict]
    make_application: Callable[..., dict]  # (rec, to_po=False): to_po = straight to the block office (v1.6.0)
    make_allowance: Callable[[dict], dict]
    make_letter: Callable[[str, dict], dict]                      # (kind, record) -> {kind: pdf path}
    llm_extract: Callable[..., dict | None] | None = None
    demo_date: date | None = None  # demo: a check-in that jumped ahead to its deadline (now() returns this day)
    origin: str = ""  # v1.11.0: the address the call started from (QR fallback); kept with the call's state


def redact(text: str) -> str:
    """Hide digits after OTP/PIN/bank words so they are never stored."""
    return re.sub(r"\d", "•", text)


@dataclass
class Call:
    svc: Services
    kind: str = "request"            # "request" | "checkin"
    lang: str = "hi"
    caller_id: str = ""
    request_id: str | None = None    # set at proof, or the request being checked in on
    which: str | None = None         # check-in: one of rules.CHECKIN_KINDS
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    state: str = "CONSENT"
    f: dict = field(default_factory=lambda: {"names": [], "job_card": None, "job_card_photo": None,
                                             "village": None, "start_date": None, "days": None,
                                             "card_held": None})  # v1.6.0: who holds the card the worker hasn't
    failures: dict = field(default_factory=dict)
    silence: int = 0
    pending: str | None = None
    correction: bool = False
    queue: list = field(default_factory=list)
    confirming: list = field(default_factory=list)
    offered_photo: bool = False
    pause: dict | None = None
    pause_cleared: bool = False
    last_q: dict | None = None
    transcript: list = field(default_factory=list)
    ended: bool = False
    consent: bool = False
    extractor: str = "rules"
    before_delete: str | None = None  # state to return to if the caller says "na" to deleting
    channel: str = "web"              # "web" (the app) or "phone" (a real phone line, see phone.py)
    phone_sid: str | None = None      # the phone line's id for this call
    offer: str | None = None          # due-date check-in: what the caller may say yes to ("both" | "allowance")
    repeats: dict = field(default_factory=dict)  # "say that again" per question (free twice, then it counts)
    last_fail: str | None = None      # why the last answer failed ("confused" ends more gently than noise)
    wages_unpaid: bool = False        # check-in: "work came, the wages didn't"
    clarified_work: bool = False      # check-in: asked once whether work came, after "the money didn't come"
    retries: int = 0                  # our speech-to-text failed (not the caller): asked again for free, twice
    last_step: bool = False           # phone, Twilio trial: this answer is the last the call can take (no new question)
    returning: str | None = None      # v1.6.0: this caller's latest receipt (greeted by name, after a name check)
    pause_declined: int = 0           # v1.6.0: "no" to moving the start date past the farm pause
    pause_kept: dict | None = None    # v1.6.0: the pause the worker's own date falls in, recorded as asked
    idem_key: str | None = None       # v1.11.0: the last turn's Idempotency-Key ...
    idem_resp: dict | None = None     # ... and its answer: a retried request gets this answer again, nothing re-run
    phone_step: int = 0               # v1.12.0: phone webhooks taken so far; each Gather's address carries it (&s=),
    #                                   so a repeated webhook is answered from idem_resp and never advances the call
    seq: int = 0                      # v1.14.0: changes made through the web API so far; the call screen sends back
    #                                   the last one it saw, so an instance holding an older copy of the call (Redis
    #                                   away, turns spread over instances) answers "try again" instead of a stale turn

    # ------------------------------------------------------------------ public API
    def start(self) -> dict:
        if self.kind == "checkin":
            rec = self.svc.get_request(self.request_id or "")
            if not rec:
                raise ValueError("unknown request")
            self.lang = rec.get("lang") or self.lang
            self.caller_id = rec.get("phone") or self.caller_id
            self.state = "CHECKIN_ASK"
            q = self._checkin_question()
            return self._say([q], question=q)
        rec = self.svc.get_request(self.returning) if self.returning else None
        name = ((rec.get("names") or [{}])[0].get("name") if rec else None) or None
        if name:  # v1.6.0: a caller with a receipt: the name is checked first, nothing else is said before a yes
            self.state = "RETURNING"
            q = self._returning_question()
            return self._say([q], question=q)
        self.returning = None
        self.state = "CONSENT"
        q = P.render("consent", self.lang)
        return self._say([q], question=q)

    def turn(self, text: str | None, confidence: float | None = None, peak: float | None = None,
             event: str | None = None, stt_lang: str | None = None, stt_prob: float | None = None,
             shown: str | None = None) -> dict:
        """`shown`: what goes in the transcript instead of `text`, e.g. "⌨ 1" for a key press read as "haan"."""
        if self.ended:
            return self._response([], listen=False)
        if event == "retry":
            # v1.5.0: Sarvam's speech-to-text failed or was too slow: that is our fault, not the caller's, so the
            # question comes again without counting against them (twice a call; after that it counts as unclear).
            self.retries += 1
            if self.retries <= 2:
                return self.recover()
            event = "unclear"
        if event == "no_speech":
            return self._on_silence()
        self.silence = 0
        text = (text or "").strip()
        unclear = (event == "unclear" or not text
                   or (confidence is not None and 0 < confidence < 0.35)
                   or (peak is not None and 0 <= peak < 0.008 and len(text) < 4))
        if unclear:
            self._log("caller", shown or text or "…")
            return self._fail(self._fail_key(), "unclear")

        said = shown or text
        reply = " ".join(t.key for t in tokenize(text))
        if self.state == "CONSENT" and reply in CONSENT_IDENTITY_QUESTIONS:
            self._log("caller", said)
            q = P.render("consent_simple", self.lang)
            return self._say([P.render("consent_identity", self.lang), q], question=q)
        if (self.state in ("REQUEST", "ASK") and reply in CONSENT_IDENTITY_QUESTIONS
                and self.repeats.get(self._fail_key(), 0) < 2):
            # v1.8.1: "आप कौन हो?" in the middle of the details is answered too (who we are), then the same question
            # again. Not a strike; free twice per question, shared with "say that again".
            self._log("caller", said)
            k = self._fail_key()
            self.repeats[k] = self.repeats.get(k, 0) + 1
            q = self.last_q or self._requestion()
            return self._say([P.render("consent_identity", self.lang), q], question=q, repeated=True,
                             focus=self.pending if self.state == "ASK" else None)
        affirmative = reply in EXACT_AFFIRMATIONS
        not_yet = self.state == "CHECKIN_ASK" and reply == "not yet" and "?" not in text
        if affirmative:
            if self.state not in self.YESNO_STATES or self.state == "DELETE_CONFIRM" or "?" in text:
                self._log("caller", said)
                return self._fail(self._fail_key(), "not_understood")
            ex = Extraction(yes_no="yes")
        elif not_yet:
            ex = Extraction(yes_no="no")
        else:
            ex = extract(text, self.today, target=self._target())
        if reply in HEARING_CHECKS and not ex.found():
            ex.repeat = True  # v1.8.1: "hello, can you hear me?" asks for the question again; it is never an answer
        pre: list[dict] = []

        # Language is locked. The recogniser's guess and the transcript's script never switch it (that is what
        # made Hindi calls jump to Odia); the answer is understood in any of the four scripts and the agent goes
        # on in the call's language. Only an explicit request ("Telugu lo matladandi") or the helper's menu
        # (set_language) changes it.
        if ex.lang_request and self.state != "DELETE_CONFIRM":
            self._log("caller", said)
            if ex.lang_request == self.lang:
                q = self.last_q or self._requestion()
                return self._say([q], question=q)
            return self.set_language(ex.lang_request)
        if not (affirmative or not_yet) and self._other_language(ex, text, stt_lang, stt_prob):
            self._log("caller", said)
            m = P.render("unsupported_language", self.lang, union_phone=P.phone_slot(self._union_phone()))
            return self._say([m, self.last_q] if self.last_q else [m], question=self.last_q)

        if ex.delete_request and self.state != "DELETE_CONFIRM":
            self._log("caller", said)
            return self._ask_delete(pre)
        if ex.stop_calls and self.kind == "checkin" and self.state != "DELETE_CONFIRM":
            self._log("caller", said)
            return self._stop_calls(pre)
        if ex.sensitive:
            self._log("caller", redact(said))
            return self._say(pre + [P.render("sensitive", self.lang), self._requestion()], question=self.last_q)

        self._log("caller", said)
        # "फिर से बोलिए" is a request to hear the question again, and "समझ नहीं आया" / "पता नहीं" is confusion:
        # neither is ever a "no". The question comes again (in simpler words after confusion); a second confusion
        # hands the caller to a helper instead of ending as if they had refused.
        if ex.repeat and not ex.found() and self.state != "ENDED":
            return self._repeat_question(pre)
        if ex.confused and ex.yes_no is None and not ex.found() and (self.state in self.YESNO_STATES
                                                                    or ex.confused_only):
            # (at a name, village, date or number question too: "समझ नहीं आया" is never taken as the answer)
            return self._fail(self._fail_key(), "confused", pre)
        if (self.state in ("REQUEST", "ASK") and reply in WORK_REQUEST_ONLY and not ex.found()
                and self.repeats.get(self._fail_key(), 0) < 2):
            # v1.8.0: "मुझे काम चाहिए" / "I need work" where the details were asked is what the call is for, not a
            # wrong answer. Nothing is counted against the caller: at the open question the agent goes on to one
            # detail at a time ("What is your name?"), at a single question it asks that question again (twice per
            # question, shared with "say that again"; after that it is "not understood" as before).
            k = self._fail_key()
            self.repeats[k] = self.repeats.get(k, 0) + 1
            if self.state == "REQUEST":
                return self._ask("names", pre)
            q = self.last_q or self._requestion()
            return self._say(pre + [q], question=q, repeated=True, focus=self.pending)
        handler = getattr(self, f"_s_{self.state.lower()}", None)
        if handler is None:
            return self._response(pre, listen=False)
        return handler(text, ex, pre)

    PHOTO_STATES = ("REQUEST", "ASK", "READBACK", "WHICH_WRONG", "FIELD_CONFIRM", "ANYTHING_ELSE", "JOBCARD_PHOTO")
    # Questions answered with a yes or a no: here "I didn't understand" must never be read as a no.
    YESNO_STATES = ("CONSENT", "READBACK", "FIELD_CONFIRM", "ANYTHING_ELSE", "PAUSE_OFFER", "SHARE", "CALLBACK",
                    "JOBCARD_PHOTO", "CHECKIN_ASK", "GRIEVANCE_OFFER", "REFUSAL_OFFER", "DELETE_CONFIRM", "RETURNING",
                    "RETURNING_NEW")
    # The plainer way to ask a question again after "I didn't understand".
    SIMPLE = {"consent": "consent_simple", "checkin_intro": "checkin_simple", "checkin_clarify_work": "checkin_simple",
              "drafts_offer": "drafts_offer_simple", "allowance_offer": "allowance_offer_simple",
              "checkin_intro_wages": "wages_simple", "checkin_intro_grievance": "grievance_simple",
              "refusal_offer": "refusal_offer_simple", "returning_new": "returning_new_simple"}

    def accepts_photo(self) -> bool:
        """A job-card photo only makes sense while the details are being collected: never before
        consent, never after the receipt is made, never in a check-in call."""
        return (self.kind == "request" and not self.ended and not self.request_id
                and self.state in self.PHOTO_STATES)

    def failed_here(self) -> int:
        """How often the current question was not understood (the phone line then offers the keypad first)."""
        return self.failures.get(self._fail_key(), 0)

    def photo_not_now(self) -> dict:
        if self.ended:
            return self._response([], listen=False)
        q = self._requestion()
        return self._say([P.render("photo_not_now", self.lang), q], question=q)

    def recover(self) -> dict:
        """Something unexpected went wrong on our side: apologise and ask the last question again,
        so the call carries on instead of stopping with an error."""
        if self.ended:
            return self._response([], listen=False)
        q = self.last_q or self._requestion()
        return self._say([P.render("not_understood", self.lang), q], question=q)

    def out_of_steps(self) -> dict:
        """End the call now, the way its last allowed phone step does (see _out_of_steps)."""
        if self.ended:
            return self._response([], listen=False)
        return self._out_of_steps([])

    def _out_of_steps(self, pre: list, extra: dict | None = None) -> dict:
        """v1.5.0, the phone line on a Twilio trial: Twilio cuts a trial call off at its 10th step with its own
        English message, and the answer in progress is lost. So on the last step the app allows (last_step), the
        call says what this answer decided and then ends, in words, instead of asking another question. Nothing is
        lost: a request in progress is saved as an incomplete receipt and the union calls back to finish it; a
        receipt's number is read out twice; a check-in keeps the answers already given. Nothing is deleted or
        shared without the caller's yes."""
        keep = {k: v for k, v in (extra or {}).items() if k in ("receipt", "checkpoint_audio")}
        said_number = any(m and m.get("key") == "proof_phone" for m in pre)
        if self.kind == "checkin":
            if self.request_id and self.svc.get_request(self.request_id):
                self.svc.update_request(self.request_id, {"callback_requested": True})
            return self._end(pre + [P.render("steps_end_checkin", self.lang)], **keep)
        rec = self.svc.get_request(self.request_id) if self.request_id else None
        if not self.consent or (self.state == "DELETE_CONFIRM" and not rec):
            self.transcript = []  # nothing agreed (or the caller was asking to delete): nothing new is kept
            return self._end(pre + [P.render("steps_end_nothing", self.lang)], deleted=True)
        if rec:
            if said_number:  # "recorded, receipt number ... once more ..." was just said: no third and fourth time
                return self._end(pre + [P.render("goodbye", self.lang)], **keep)
            if rec.get("status") == "incomplete" and rec.get("incomplete_reason") != "card_held":
                # "shall the union call you back?" got no answer
                self.svc.update_request(self.request_id, {"callback_requested": True})
                key = "steps_end_saved"
            else:
                key = "steps_end_receipt"
            return self._end(pre + [P.render(key, self.lang, rid=P.receipt_slot(self.request_id))], **keep)
        rec = self._record("incomplete", self._fail_key())
        rec = self.svc.save_request(rec) or rec
        self.request_id = rec["id"]
        self.svc.update_request(rec["id"], {"callback_requested": True})
        rec["callback_requested"] = True
        return self._end(pre + [P.render("steps_end_saved", self.lang, rid=P.receipt_slot(rec["id"]))], receipt=rec,
                         checkpoint_audio=True)

    def photo_uploaded(self, path: str) -> dict:
        if not self.accepts_photo():
            return self.photo_not_now()
        self.f["job_card_photo"] = path
        if not self.f.get("job_card"):
            self.f["job_card"] = None
        self._log("caller", "[job card photo]")
        msg = P.render("photo_received", self.lang)
        if self.correction:
            return self._confirm_fields(["job_card"], [msg])
        return self._after_collect([msg])

    def set_language(self, lang: str) -> dict:
        """The helper's language menu, or the caller asked for a language: say so in it and ask again."""
        lang = P.norm_lang(lang)
        self.lang = lang
        if self.ended:
            return self._response([], listen=False)
        q = self._requestion()
        return self._say([P.render("lang_switched", lang), q], question=q)

    @staticmethod
    def _other_language(ex: Extraction, text: str, stt_lang: str | None, stt_prob: float | None) -> bool:
        """A language the app doesn't speak (Bengali, Tamil, Urdu ...): say which ones it does."""
        if ex.script_lang == "other":
            return True
        return bool(stt_lang and stt_lang not in SARVAM_LANG and stt_prob is not None and stt_prob >= 0.8
                    and len(text) > 6)

    def hangup(self) -> dict:
        """Caller ended the call. Nothing is saved unless the request was already recorded."""
        self.ended = True
        self.state = "ENDED"
        self._flush_transcript()
        return self._response([], listen=False, deleted=not self.request_id and self.kind == "request")

    # ------------------------------------------------------------------ helpers
    @property
    def today(self) -> date:
        return self.svc.now().date()

    def _settings(self) -> dict:
        return self.svc.settings()

    def _union_phone(self) -> str:
        return self._settings().get("union", {}).get("phone", "")

    def _block_phone(self) -> str:
        return self._settings().get("block_office", {}).get("phone", "")

    def _log(self, who: str, text: str, msg: dict | None = None):
        item = {"t": self.svc.now().isoformat(timespec="seconds"), "who": who, "text": text}
        if msg:
            item["en"] = msg.get("en")
            item["roman"] = msg.get("roman")
            item["lang"] = msg.get("lang")
        self.transcript.append(item)

    def _target(self) -> str | None:
        if self.state == "ASK":
            return self.pending
        if self.state == "CHECKIN_DAYS":
            return "days"
        return None

    def _fail_key(self) -> str:
        if self.state == "ASK":
            return self.pending or "request"
        return self.state.lower()

    def _missing(self) -> list[str]:
        out = []
        if not self.f["names"]:
            out.append("names")
        if not (self.f["job_card"] or self.f["job_card_photo"] or self.f["card_held"]):
            out.append("job_card")
        if not self.f["village"]:
            out.append("village")
        if not self.f["start_date"]:
            out.append("start_date")
        if not self.f["days"]:
            out.append("days")
        return out

    def _question_for(self, field_name: str) -> dict:
        key = "ask_names_again" if (field_name == "names" and self.correction) else f"ask_{field_name}"
        return P.render(key, self.lang)

    def _requestion(self) -> dict:
        """Re-render the current question in the current language."""
        s = self.state
        if s == "CONSENT":
            return P.render("consent_again" if self.returning else "consent", self.lang)
        if s == "RETURNING":
            return self._returning_question()
        if s == "RETURNING_NEW":
            return P.render("returning_new", self.lang)
        if s == "REQUEST":
            return P.render("request", self.lang)
        if s == "ASK" and self.pending:
            return self._question_for(self.pending)
        if s == "READBACK":
            return self._readback_msg()
        if s == "WHICH_WRONG":
            return P.render("what_wrong", self.lang)
        if s == "FIELD_CONFIRM":
            return self._field_confirm_msg(self.confirming)
        if s == "ANYTHING_ELSE":
            return P.render("anything_else", self.lang)
        if s == "PAUSE_OFFER" and self.pause:
            return self._pause_msg()
        if s == "SHARE":
            return P.render("share_ask", self.lang)
        if s == "CALLBACK":
            return P.render("incomplete", self.lang, rid=P.receipt_slot(self.request_id or ""))
        if s == "JOBCARD_PHOTO":
            return P.render("jobcard_photo_offer", self.lang)
        if s == "CHECKIN_ASK":
            return self._checkin_question()
        if s == "GRIEVANCE_OFFER":
            return self._offer_question()
        if s == "REFUSAL_OFFER":
            return P.render("refusal_offer", self.lang)
        if s == "CHECKIN_DAYS":
            return P.render("checkin_ask_days", self.lang)
        if s == "DELETE_CONFIRM":
            return P.render("delete_confirm", self.lang)
        return self.last_q or P.render("say_yes_no", self.lang)

    # ------------------------------------------------------------------ extraction
    def _extract_fields(self, text: str, ex: Extraction, target: str | None) -> Extraction:
        """Fill gaps in the current work request; identifiers stay on the speech/keypad path."""
        if not self.svc.llm_extract or target == "job_card" or ex.card_held:
            return ex
        fields = ("names", "village", "days", "start_date")
        if target:
            fields = (target,)
        elif self.state != "REQUEST" and ex.found():
            return ex  # a single understood correction is enough
        missing = {field for field in fields if not getattr(ex, field, None)}
        if "days" in fields and has_conflicting_durations(text):
            # The first duration may describe an earlier job. Ask again if the model times out.
            missing.add("days")
            ex.days = None
        if not missing:
            return ex
        try:
            data = self.svc.llm_extract(text=text, target=target, today=self.today, lang=self.lang,
                                        channel=self.channel)
        except Exception:  # noqa: BLE001 - LLM problems must never break the call
            data = None
        if not isinstance(data, dict):
            return ex
        if "names" in missing and isinstance(data.get("names"), list):
            ex.names = [{"name": n["name"], "rel": n.get("rel") if isinstance(n.get("rel"), str) else None}
                        for n in data["names"] if isinstance(n, dict) and isinstance(n.get("name"), str)
                        and n["name"].strip()]
        if "village" in missing and isinstance(data.get("village"), str) and data["village"].strip():
            ex.village = data["village"]
        if "start_date" in missing and isinstance(data.get("start_date"), str):
            try:
                ex.start_date = date.fromisoformat(data["start_date"])
            except ValueError:
                pass
        if "days" in missing and str(data.get("days", "")).isascii() and str(data.get("days", "")).isdigit():
            n = int(data["days"])
            heard = durations_in(text, target)
            # v1.7.0: only a duration the caller actually said. With none heard, never the day of a date said in
            # the same breath ("15 जनवरी से ..."): the days are then asked for again.
            said_date = ex.start_date.day if ex.start_date else None
            if (n in heard) if heard else (n != said_date):
                ex.days = n
        if any(getattr(ex, field, None) for field in missing):
            self.extractor = "llm"
        return ex

    def _apply(self, ex: Extraction, target: str | None = None) -> tuple[list[str], list[tuple[str, str]]]:
        applied: list[str] = []
        errors: list[tuple[str, str]] = []
        if ex.names:
            if ex.names_append and self.f["names"]:
                existing = {n["name"] for n in self.f["names"]}
                self.f["names"] += [n for n in ex.names if n["name"] not in existing]
            else:
                self.f["names"] = ex.names
            applied.append("names")
        if ex.job_card:
            if rules.valid_job_card(ex.job_card):
                self.f["job_card"] = ex.job_card
                self.f["card_held"] = None  # the number after all: an ordinary receipt
                applied.append("job_card")
            else:
                errors.append(("job_card", "jobcard_invalid"))
        elif ex.job_card_heard and target == "job_card":
            errors.append(("job_card", "jobcard_invalid"))
        if ex.village:
            self.f["village"] = ex.village
            applied.append("village")
        if ex.start_date:
            err = rules.check_start(ex.start_date, self.today)
            if err:
                errors.append(("start_date", err))
            else:
                self.f["start_date"] = ex.start_date
                applied.append("start_date")
        if ex.days is not None:
            err = rules.check_days(ex.days)
            if err:
                errors.append(("days", err))
            else:
                self.f["days"] = ex.days
                applied.append("days")
        return applied, errors

    # ------------------------------------------------------------------ states
    # ------------------------------------------------------------------ v1.6.0: a caller who already has a receipt
    def _returning_question(self) -> dict:
        rec = self.svc.get_request(self.returning or "") or {}
        name = ((rec.get("names") or [{}])[0].get("name")) or ""
        return P.render("returning_name", self.lang, name=P.names_slot([{"name": name, "rel": None}]))

    def _returning_status(self, rec: dict) -> dict:
        """The receipt's status, and nothing else: no job card, no village, no family names."""
        rid = P.receipt_slot(rec["id"])
        status = rec.get("status")
        if not rules.has_clock(rec):  # incomplete (a card that was held counts once its number is added)
            return P.render("returning_incomplete", self.lang, rid=rid)
        if status == "work_given":
            return P.render("returning_work", self.lang, rid=rid)
        filed = rules._d(((rec.get("case") or {}).get("grievance") or {}).get("filed_on"))
        if filed:
            return P.render("returning_complaint", self.lang, rid=rid, date=P.date_slot(filed))
        due = rules.effective_due(rec)
        if not due:
            return P.render("returning_incomplete", self.lang, rid=rid)
        key = "returning_late" if (status == "overdue" or self.today > due) else "returning_waiting"
        return P.render(key, self.lang, rid=rid, due=P.date_slot(due))

    def _s_returning(self, text, ex: Extraction, pre):
        if ex.yes_no == "yes":
            rec = self.svc.get_request(self.returning or "")
            if not rec:  # deleted meanwhile: a fresh request
                return self._not_returning(pre)
            self.state = "RETURNING_NEW"
            q = P.render("returning_new", self.lang)
            return self._say(pre + [self._returning_status(rec), q], question=q)
        if ex.yes_no == "no":
            return self._not_returning(pre)
        return self._fail("returning", "yesno", pre)

    def _not_returning(self, pre: list):
        """Someone else on this phone: nothing about the receipt is said; a request of their own, if they consent."""
        self.state = "CONSENT"
        q = P.render("consent_again", self.lang)
        return self._say(pre + [q], question=q)

    def _s_returning_new(self, text, ex: Extraction, pre):
        if ex.yes_no == "yes":  # the question said the call is recorded: this yes is the consent
            return self._s_consent(text, ex, pre)
        if ex.yes_no == "no":
            return self._returning_bye(pre)
        return self._fail("returning_new", "yesno", pre)

    def _returning_bye(self, pre: list):
        self.transcript = []  # no consent to record this call: nothing is kept
        return self._end(pre + [P.render("returning_bye", self.lang, rid=P.receipt_slot(self.returning or ""))],
                         deleted=True)

    def _s_consent(self, text, ex: Extraction, pre):
        if ex.yes_no == "yes":
            self.consent = True
            self.state = "REQUEST"
            q = P.render("request", self.lang)
            return self._say(pre + [q], question=q, start_recording=True)
        if ex.yes_no == "no":
            self.ended, self.state = True, "ENDED"
            self.transcript = []
            return self._say(pre + [P.render("consent_declined", self.lang)], listen=False, deleted=True)
        return self._fail("consent", "yesno", pre)

    def _s_request(self, text, ex: Extraction, pre):
        ex = self._extract_fields(text, ex, None)
        applied, errors = self._apply(ex)
        held = self._card_held_now(ex)
        if held:
            pre = pre + [P.render("card_held_noted", self.lang)]
            errors = [e for e in errors if e[0] != "job_card"]
        if errors:
            fld, err = errors[0]
            return self._fail(fld, err, pre, ask_alone=True)
        if not applied and not held:
            if ex.off_topic:
                m = P.render("off_topic", self.lang, union_phone=P.phone_slot(self._union_phone()))
                return self._ask("names", pre + [m])
            return self._ask("names", pre + [P.render("not_understood", self.lang)])
        return self._after_collect(pre)

    def _s_ask(self, text, ex: Extraction, pre):
        fld = self.pending
        ex = self._extract_fields(text, ex, fld)
        if self._card_held_now(ex):  # v1.6.0: "कार्ड मुखिया जी के पास है": go on without the number
            pre = pre + [P.render("card_held_noted", self.lang)]
            if fld == "job_card":
                self._apply(ex)  # anything else said with it is kept
                return self._confirm_fields(["job_card"], pre) if self.correction else self._after_collect(pre)
            if not ex.found() and not self.correction:
                return self._after_collect(pre)
        applied, errors = self._apply(ex, target=fld)
        if fld in applied:
            if self.correction:
                return self._confirm_fields([fld] + [a for a in applied if a != fld], pre)
            return self._after_collect(pre)
        own_err = next((e for f_, e in errors if f_ == fld), None)
        if own_err:
            return self._fail(fld, own_err, pre)
        if applied and not self.correction:
            # they told us something else; keep it and ask again for this field
            return self._fail(fld, "not_understood", pre)
        if ex.off_topic:
            m = P.render("off_topic", self.lang, union_phone=P.phone_slot(self._union_phone()))
            q = self._question_for(fld)
            return self._say(pre + [m, q], question=q, focus=fld)
        return self._fail(fld, "not_understood", pre)

    def _differs(self, ex: Extraction) -> bool:
        for f_, v in ex.found().items():
            cur = self.f.get(f_)
            if f_ == "names":
                if [n["name"] for n in v] != [n["name"] for n in (cur or [])] or ex.names_append:
                    return True
            elif v != cur:
                return True
        return False

    def _s_readback(self, text, ex: Extraction, pre):
        if ex.found() and self._differs(ex):
            return self._correct(text, ex, pre)
        if ex.nothing_wrong or ex.yes_no == "yes":
            return self._after_confirm(pre)
        if ex.yes_no == "no":
            self.state = "WHICH_WRONG"
            q = P.render("what_wrong", self.lang)
            return self._say(pre + [q], question=q)
        fields = self._mentioned(ex, text)
        if fields:
            return self._start_corrections(fields, pre)
        ex = self._extract_fields(text, ex, None)
        if ex.found():
            return self._correct(text, ex, pre)
        return self._fail("readback", "yesno", pre)

    def _s_which_wrong(self, text, ex: Extraction, pre):
        if ex.nothing_wrong:
            return self._after_confirm(pre)
        if ex.found() and self._differs(ex):
            return self._correct(text, ex, pre)
        fields = self._mentioned(ex, text)
        if fields:
            return self._start_corrections(fields, pre)
        ex = self._extract_fields(text, ex, None)
        if ex.found():
            return self._correct(text, ex, pre)
        return self._fail("which_wrong", "which_field", pre)

    def _s_field_confirm(self, text, ex: Extraction, pre):
        if ex.found() and self._differs(ex):
            return self._correct(text, ex, pre)
        if ex.yes_no == "yes":
            if self.queue:
                return self._ask(self.queue.pop(0), pre, correction=True)
            self.state = "ANYTHING_ELSE"
            q = P.render("anything_else", self.lang)
            return self._say(pre + [q], question=q)
        if ex.yes_no == "no":
            return self._ask(self.confirming[0], pre, correction=True)
        return self._fail("field_confirm", "yesno", pre)

    def _s_anything_else(self, text, ex: Extraction, pre):
        if ex.found() and self._differs(ex):
            return self._correct(text, ex, pre)
        if ex.nothing_wrong or ex.yes_no == "no":
            return self._after_confirm(pre)
        fields = self._mentioned(ex, text)
        if fields:
            return self._start_corrections(fields, pre)
        if ex.yes_no == "yes":
            self.state = "WHICH_WRONG"
            q = P.render("what_wrong", self.lang)
            return self._say(pre + [q], question=q)
        return self._fail("anything_else", "yesno", pre)

    def _s_pause_offer(self, text, ex: Extraction, pre):
        if ex.start_date:
            self.pause_cleared = False
            return self._correct(text, ex, pre)
        if ex.yes_no == "yes" and self.pause:
            resume = self.pause["end"] + timedelta(days=1)
            self.f["start_date"] = resume
            self.pause_cleared = True
            m = P.render("farm_pause_yes", self.lang, resume=P.date_slot(resume), weekday=P.weekday_slot(resume),
                         days=P.days_slot(self.f["days"]))
            return self._proof(pre + [m])
        if ex.yes_no == "no":
            self.pause_declined += 1
            if self.pause_declined >= 2:
                return self._keep_paused_date(pre)
            return self._ask("start_date", pre + [P.render("farm_pause_no", self.lang)], correction=True)
        return self._fail("pause_offer", "yesno", pre)

    def _keep_paused_date(self, pre: list):
        """Keep the worker's requested date and record the farm pause separately."""
        self.pause_kept = dict(self.pause or {})
        self.pause_cleared = True
        return self._proof(pre + [P.render("farm_pause_kept", self.lang)])

    def _s_share(self, text, ex: Extraction, pre):
        if ex.yes_no == "yes":
            return self._finish_share(True, pre)
        if ex.yes_no == "no":
            return self._finish_share(False, pre)
        return self._fail("share", "yesno", pre)

    def _s_callback(self, text, ex: Extraction, pre):
        if ex.yes_no == "yes":
            self.svc.update_request(self.request_id, {"callback_requested": True})
            return self._end(pre + [P.render("callback_yes", self.lang), P.render("goodbye", self.lang)])
        if ex.yes_no == "no":
            return self._end(pre + [P.render("callback_no", self.lang), P.render("goodbye", self.lang)])
        return self._fail("callback", "yesno", pre)

    def _s_jobcard_photo(self, text, ex: Extraction, pre):
        if self._card_held_now(ex):
            return self._after_collect(pre + [P.render("card_held_noted", self.lang)])
        if ex.job_card and rules.valid_job_card(ex.job_card):
            self.f["job_card"] = ex.job_card
            return self._after_collect(pre)
        if ex.yes_no == "yes":
            q = P.render("photo_button", self.lang)
            return self._say(pre + [q], question=q, await_photo=True, listen=False)
        if ex.yes_no == "no":
            return self._incomplete(pre, "job_card")
        return self._fail("jobcard_photo", "yesno", pre)

    def _s_checkin_ask(self, text, ex: Extraction, pre):
        if self.which in ("enquiry", "resolve"):
            return self._grievance_answer(ex, pre)
        if self.which == "wages":
            return self._wages_answer(ex, pre)
        if ex.refused and not ex.work_no_pay:
            return self._refused(pre)
        if ex.work_no_pay:
            self.wages_unpaid = True  # "काम मिला पर पैसा नहीं मिला": a yes for the work, the wages go to the helper
        elif ex.pay_no and not ex.work_said and not self.clarified_work:
            # "पैसा नहीं मिला" answers a question we didn't ask: was there work? Ask that once, plainly.
            self.clarified_work = self.wages_unpaid = True
            q = P.render("checkin_clarify_work", self.lang)
            return self._say(pre + [q], question=q)
        if ex.yes_no == "yes" or (ex.days and ex.yes_no != "no"):
            if ex.days and not rules.check_days(ex.days):
                return self._log_work(ex.days, pre)
            self.state = "CHECKIN_DAYS"
            q = P.render("checkin_ask_days", self.lang)
            return self._say(pre + [q], question=q)
        if ex.yes_no == "no":
            self.wages_unpaid = False  # no work, so no wages to chase: the allowance path takes over
            return self._no_work(pre)
        return self._fail("checkin_ask", "yesno", pre)

    def _s_checkin_days(self, text, ex: Extraction, pre):
        if ex.pay_no or ex.work_no_pay:
            self.wages_unpaid = True  # "दस दिन, पर पैसा नहीं मिला"
        if ex.days and not rules.check_days(ex.days):
            return self._log_work(ex.days, pre)
        return self._fail("checkin_days", "not_understood", pre)

    def _s_refusal_offer(self, text, ex: Extraction, pre):
        if ex.yes_no == "yes":
            return self._refusal_drafts(pre)
        if ex.yes_no == "no":
            return self._decline_drafts(pre)
        return self._fail("refusal_offer", "yesno", pre)

    def _s_grievance_offer(self, text, ex: Extraction, pre):
        if ex.yes_no == "yes":
            return self._prepare_drafts(pre)
        if ex.yes_no == "no":
            return self._decline_drafts(pre)
        return self._fail("grievance_offer", "yesno", pre)

    # ------------------------------------------------------------------ flow pieces
    def _card_held_now(self, ex: Extraction) -> bool:
        """v1.6.0 item 7: the job card is with the mukhiya (panchayat, mate ...). The call goes on without its number;
        the receipt is dated today and a helper adds the number later. A valid number said with it wins."""
        if not ex.card_held or self.f["job_card"] or (ex.job_card and rules.valid_job_card(ex.job_card)):
            return False
        self.f["card_held"] = ex.card_held
        return True

    def _held(self) -> str | None:
        return None if self.f["job_card"] else self.f["card_held"]

    def _ask(self, fld: str, pre: list, correction: bool | None = None):
        if correction is not None:
            self.correction = correction
        self.state = "ASK"
        self.pending = fld
        q = self._question_for(fld)
        return self._say(pre + [q], question=q, focus=fld)

    def _after_collect(self, pre: list):
        missing = self._missing()
        if missing:
            return self._ask(missing[0], pre, correction=False)
        self.state = "READBACK"
        self.correction = False
        q = self._readback_msg()
        return self._say(pre + [q], question=q, focus="all")

    def _readback_msg(self) -> dict:
        d = self.f["start_date"]
        return P.render("readback", self.lang, names=P.names_slot(self.f["names"]),
                        village=P.village_slot(self.f["village"]), date=P.date_slot(d), weekday=P.weekday_slot(d),
                        days=P.days_slot(self.f["days"]),
                        jobcard=P.job_card_slot(self.f["job_card"], bool(self.f["job_card_photo"]), self._held()))

    def _mentioned(self, ex: Extraction, text: str) -> list[str]:
        fields = [f_ for f_ in FIELDS if f_ in ex.mentions]
        if not fields:
            low = text.lower()
            if self.f["village"] and self.f["village"].lower() in low:
                fields.append("village")
            if any(n["name"].lower() in low for n in self.f["names"]):
                fields.append("names")
        return fields

    def _start_corrections(self, fields: list[str], pre: list):
        self.queue = fields[1:]
        return self._ask(fields[0], pre, correction=True)

    def _correct(self, text, ex: Extraction, pre):
        applied, errors = self._apply(ex)
        if applied:
            if "start_date" in applied:
                self.pause_cleared = False
            return self._confirm_fields(applied, pre)
        if errors:
            fld, err = errors[0]
            self.correction = True
            return self._fail(fld, err, pre, ask_alone=True)
        return self._fail(self._fail_key(), "not_understood", pre)

    def _field_confirm_msg(self, fields: list[str]) -> dict:
        value = P.join_slots([P.field_value_slot(f_, self.f) for f_ in fields])
        return P.render("field_confirm", self.lang, value=value)

    def _confirm_fields(self, fields: list[str], pre: list):
        self.state = "FIELD_CONFIRM"
        self.confirming = fields
        self.correction = True
        q = self._field_confirm_msg(fields)
        return self._say(pre + [q], question=q, focus=fields[0])

    def _state_name(self) -> str | None:
        """The state on the job card, else the helper's default for this call's language (a Telugu call
        without a card is not filed under Bihar)."""
        return rules.state_from_job_card(self.f["job_card"]) or rules.default_state_for(self.lang, self._settings())

    def _after_confirm(self, pre: list):
        self.correction = False
        state_name = self._state_name()
        if not self.pause_cleared:
            w = rules.pause_window(state_name, self.f["start_date"], self._settings())
            if w and self.pause_declined:  # declined once already and asked again for a date in a pause
                self.pause = w
                return self._keep_paused_date(pre)
            if w:
                self.pause = w
                self.state = "PAUSE_OFFER"
                q = self._pause_msg()
                return self._say(pre + [q], question=q, focus="start_date")
        return self._proof(pre)

    def _pause_msg(self) -> dict:
        d = self.f["start_date"]
        resume = self.pause["end"] + timedelta(days=1)
        return P.render("farm_pause", self.lang, date=P.date_slot(d), end=P.date_slot(self.pause["end"]),
                        resume=P.date_slot(resume), weekday=P.weekday_slot(resume))

    def _public_names(self) -> list[dict]:
        return [{"name": n["name"], "rel": n.get("rel")} for n in self.f["names"]]

    def _record(self, status: str, reason: str | None = None) -> dict:
        now = self.svc.now()
        start = self.f["start_date"]
        state_name = self._state_name()
        rec = {
            "id": self.svc.next_receipt_id(),
            "created_at": now.isoformat(timespec="seconds"),
            "phone": self.caller_id,
            "lang": self.lang,
            "status": status,
            "names": self._public_names(),
            "job_card": self.f["job_card"],
            "job_card_photo": self.f["job_card_photo"],
            "village": self.f["village"],
            "state": state_name,
            "start_date": start.isoformat() if start else None,
            "days": self.f["days"],
            # v1.6.0: no due date while the card is held; it is fixed (counted from today) when the number is added
            "due_date": rules.due_date(now.date(), start).isoformat() if start and not self._held()
            else None,
            "shared_with_union": False,
            "callback_requested": False,
            "transcript": list(self.transcript),
            "extractor": self.extractor,
            "incomplete_reason": reason,
            "call_id": self.id,
            "channel": self.channel,
        }
        if self._held():  # v1.6.0: who has the job card (head, panchayat, staff or other), for the letter
            rec["card_holder"] = self._held()
        if self.pause_kept:
            rec["farm_pause"] = {"start": self.pause_kept["start"].isoformat(), "end": self.pause_kept["end"].isoformat(),
                                 "label": self.pause_kept.get("label", "")}
        return rec

    def _proof(self, pre: list):
        # v1.6.0: with the card held, a dated receipt all the same, "incomplete" only until the number is added
        rec = self._record("incomplete", "card_held") if self._held() else self._record("waiting")
        rec = self.svc.save_request(rec) or rec  # now with its fingerprint, which the PDF prints as a QR code
        self.request_id = rec["id"]
        try:
            files = self.svc.make_application(rec) or {}
        except Exception:  # noqa: BLE001 - the saved receipt is the proof; a PDF problem must not stop the call
            log.exception("Could not make the application PDF for %s", rec["id"])
            files = {}
        if files:
            self.svc.update_request(rec["id"], files)
            rec.update(files)
        self.state = "SHARE"
        key = "proof_phone" if self.channel == "phone" else "proof"  # a phone caller has no paper in hand
        proof = P.render(key, self.lang, rid=P.receipt_slot(rec["id"]))
        q = P.render("share_ask", self.lang)
        return self._say(pre + [proof, q], question=q, receipt=rec, checkpoint_audio=True)

    def _finish_share(self, share: bool, pre: list):
        rec = self.svc.get_request(self.request_id) or {}
        if share:
            self.svc.update_request(self.request_id, {"shared_with_union": True,
                                                      "shared_at": self.svc.now().isoformat(timespec="seconds")})
        due = date.fromisoformat(rec["due_date"]) if rec.get("due_date") else None
        msgs = [P.render("share_yes" if share else "share_no", self.lang)]
        if due:
            msgs.append(P.render("deadline", self.lang, due=P.date_slot(due)))
        if rec.get("incomplete_reason") == "card_held":
            msgs.append(P.render("card_held_next", self.lang))
        msgs += self._pickup()
        msgs.append(P.render("goodbye", self.lang))
        return self._end(pre + msgs, shared=share)

    def _incomplete(self, pre: list, reason: str):
        rec = self._record("incomplete", reason)
        rec = self.svc.save_request(rec) or rec
        self.request_id = rec["id"]
        self.state = "CALLBACK"
        q = P.render("incomplete", self.lang, rid=P.receipt_slot(rec["id"]))
        return self._say(pre + [q], question=q, receipt=rec, checkpoint_audio=True)

    def _request_gone(self, pre: list):
        """The receipt was deleted (e.g. from the dashboard) while this check-in call was on."""
        return self._end(pre + [P.render("goodbye", self.lang)])

    def _checkin(self, answer: str, **more) -> dict:
        c = {"t": self.svc.now().isoformat(timespec="seconds"), "which": self.which, "answer": answer, **more}
        if self.svc.demo_date:
            c["demo_date"] = True  # a demo jumped ahead to this step's deadline: say so wherever it shows
        return c

    def _log_work(self, n: int | None, pre: list):
        more = {"wages_unpaid": True} if self.wages_unpaid else {}
        rec = self.svc.add_checkin(self.request_id, self._checkin("yes", days=n, **more),
                                   {"status": "work_given", "days_worked": n})
        if not rec:
            return self._request_gone(pre)
        m = P.render("checkin_logged", self.lang, n=P.days_slot(n)) if n else P.render("checkin_logged_unknown",
                                                                                         self.lang)
        return self._work_checkin_end(rec, pre + [m])

    def _work_checkin_end(self, rec: dict, msgs: list) -> dict:
        files = {}
        if self.wages_unpaid:
            rec = self._note_unpaid_wages(rec)
            msgs.append(P.render("wages_noted", self.lang))
            files = self._letter("wages", rec)
        return self._end(msgs + [P.render("goodbye", self.lang)], **({"letter": files} if files else {}))

    def _note_unpaid_wages(self, rec: dict) -> dict:
        rec = self.svc.update_case(self.request_id, {"wages": {"reported_unpaid_on": self.today.isoformat()}},
                                   "wages_reported") or rec
        self.svc.update_request(self.request_id, {"callback_requested": True})
        return rec

    def _no_work(self, pre: list):
        rec = self.svc.get_request(self.request_id)
        if not rec or not rules.effective_due(rec):  # (a card added later: the due date is on its sealed line)
            return self._request_gone(pre)
        due = rules.effective_due(rec)  # v1.6.0: from the office's stamp date once a helper enters it
        if self.which in ("before", "due") and self.today >= due:
            self.which = "due"  # on or after the due date, this is the due-date call whatever it was started as
            rec = self.svc.add_checkin(self.request_id, self._checkin("no"), {"status": "overdue"})
            if not rec:
                return self._request_gone(pre)
            # The "no work" answer is saved (the receipt turns red). Nothing else happens unless the caller says
            # yes: no, a cancel, silence, two unclear answers or a hang-up leave no application and no letter.
            self.offer = "allowance" if (rec.get("case") or {}).get("grievance") else "both"
            self.state = "GRIEVANCE_OFFER"
            q = self._offer_question()
            est = rules.allowance_estimate(rec, self._settings())
            if est:  # v1.6.0: the floor in rupees (Sec. 11(2)), the working printed on the application
                lead = P.render("checkin_no_due_amount", self.lang, days=P.days_slot(est["days"]),
                                amount=P.slot(str(int(est["amount"]))))
            else:
                lead = P.render("checkin_no_due", self.lang)
            msgs = [lead]
            if self.offer == "both":  # v1.6.0: what the complaint will say, before the caller agrees to it
                created = rules._d(rec.get("created_at")) or self.today
                msgs.append(P.render("complaint_summary", self.lang, asked=P.date_slot(created), due=P.date_slot(due)))
            return self._say(pre + msgs + [q], question=q)
        if not self.svc.add_checkin(self.request_id, self._checkin("no"), None):
            return self._request_gone(pre)
        m = P.render("checkin_no_early", self.lang, due=P.date_slot(due))
        return self._end(pre + [m, P.render("goodbye", self.lang)])

    def _refused(self, pre: list):
        """v1.6.0: "the panchayat didn't take the application / gave no dated receipt". The refusal is a sealed line
        in the record book; nothing is drafted unless the caller says yes to the application for the block office
        (Sch. II para 2(3)) and the complaint about the refusal."""
        rec = self.svc.update_case(self.request_id, {"refused": {"on": self.today.isoformat(), "via": "voice"}},
                                   "refused")
        if not rec:
            return self._request_gone(pre)
        self.state = "REFUSAL_OFFER"
        q = P.render("refusal_offer", self.lang)
        return self._say(pre + [P.render("refusal_heard", self.lang), q], question=q)

    def _refusal_drafts(self, pre: list):
        rec = self.svc.get_request(self.request_id)
        if not rec:
            return self._request_gone(pre)
        try:
            files = self.svc.make_application(rec, to_po=True) or {}
        except Exception:  # noqa: BLE001 - the refusal is already saved; a PDF problem must not stop the call
            log.exception("Could not make the block office application for %s", self.request_id)
            files = {}
        if files:
            self.svc.update_request(self.request_id, files)
        rec = self.svc.update_case(self.request_id, {"refusal": {"drafted_on": self.today.isoformat(),
                                                                 "via": "union"}}, "refusal_drafted") or rec
        letter = self._letter("refusal", rec)
        self.svc.update_request(self.request_id, {"shared_with_union": True,
                                                  "shared_at": self.svc.now().isoformat(timespec="seconds")})
        return self._end(pre + [P.render("refusal_drafted", self.lang)] + self._pickup() + self._grievance_day() +
                         [P.render("goodbye", self.lang)], letter=letter, po_application=files)

    def _pickup(self) -> list:
        """v1.6.0: who has the printed papers and where, if the helper filled it in under Settings."""
        h = self._settings().get("helper") or {}
        name, place, hours = (h.get("name") or "").strip(), (h.get("place") or "").strip(), (h.get("hours") or "").strip()
        if not (name and place):
            return []
        where = f"{place}, {hours}" if hours else place
        return [P.render("pickup", self.lang, name=P.slot(name), where=P.slot(where))]

    def _grievance_day(self) -> list:
        """v1.6.0: Sch. I para 28(a): the weekly grievance day, if the helper set one."""
        d = self._settings().get("grievance_day")
        if isinstance(d, bool) or not isinstance(d, int) or not 0 <= d <= 6:
            return []
        return [P.render("grievance_day", self.lang, day=P.weekday_slot(date(2026, 12, 14) + timedelta(days=d)))]

    # ------------------------------------------------------------------ the Act's other clocks
    def _checkin_question(self) -> dict:
        rid = P.receipt_slot(self.request_id or "")
        if self.which in ("enquiry", "resolve"):
            return P.render("checkin_intro_grievance", self.lang, rid=rid)
        if self.which == "wages":
            return P.render("checkin_intro_wages", self.lang, rid=rid)
        return P.render("checkin_intro", self.lang, rid=rid)

    def _letter(self, kind: str, rec: dict) -> dict:
        """Draft a letter; a PDF problem must never stop the call."""
        try:
            files = self.svc.make_letter(kind, rec) or {}
        except Exception:  # noqa: BLE001
            log.exception("Could not make the %s letter for %s", kind, self.request_id)
            return {}
        if files:
            self.svc.update_request(self.request_id, {"letters": {**(rec.get("letters") or {}), **files}})
        return files

    def _offer_question(self) -> dict:
        return P.render("allowance_offer" if self.offer == "allowance" else "drafts_offer", self.lang)

    def _help_line(self) -> dict:
        return P.render("help_line", self.lang, union_phone=P.phone_slot(self._union_phone()),
                        block_phone=P.phone_slot(self._block_phone()))

    def _decline_drafts(self, pre: list):
        """No, silence or two unclear answers at the offer: nothing is prepared, nothing is sent."""
        return self._end(pre + [P.render("grievance_declined", self.lang,
                                         union_phone=P.phone_slot(self._union_phone()),
                                         block_phone=P.phone_slot(self._block_phone())),
                                P.render("goodbye", self.lang)])

    def _prepare_drafts(self, pre: list):
        """The caller said yes: the allowance application, and (unless a complaint is already under way) the
        complaint letter for the union."""
        rec = self.svc.get_request(self.request_id)
        if not rec:
            return self._request_gone(pre)
        if not rules.work_late(rec, self.today):
            return self._end(pre + [P.render("still_time_work", self.lang,
                                             date=P.date_slot(rules.effective_due(rec))),
                                    P.render("goodbye", self.lang)])
        try:
            files = self.svc.make_allowance(rec) or {}
        except Exception:  # noqa: BLE001 - the "no work" answer is already saved; a PDF problem must not stop the call
            log.exception("Could not make the allowance PDF for %s", self.request_id)
            files = {}
        if files:
            self.svc.update_request(self.request_id, files)
        msgs = [P.render("allowance_drafted", self.lang)] if files else []
        if self.offer == "allowance":
            return self._end(pre + msgs + [self._help_line()] + self._pickup() + [P.render("goodbye", self.lang)],
                             allowance=files)
        return self._file_grievance(pre + msgs, allowance=files)

    def _file_grievance(self, pre: list, allowance: dict | None = None):
        """Draft the complaint and hand it to the union. The clocks start today; a helper can enter the real
        submission date and registration number once the union has filed it."""
        today = self.today.isoformat()
        rec = self.svc.update_case(self.request_id, {"grievance": {
            "drafted_on": today, "filed_on": today, "via": "union", "reg_no": None}}, "grievance")
        if not rec:
            return self._request_gone(pre)
        files = self._letter("grievance", rec)
        self.svc.update_request(self.request_id, {"shared_with_union": True,
                                                  "shared_at": self.svc.now().isoformat(timespec="seconds")})
        enquiry = rules.checkin_date(rec, "enquiry", self._settings())
        extra = {"allowance": allowance} if allowance else {}
        return self._end(pre + [P.render("grievance_drafted", self.lang, date=P.date_slot(enquiry))] + self._pickup() +
                         self._grievance_day() + [P.render("goodbye", self.lang)], letter=files, **extra)

    def _early(self, rec: dict, which: str) -> date | None:
        """If the law's deadline for this step hasn't passed yet, the day it does."""
        day = rules.checkin_date(rec, which, self._settings())
        if which == "wages":
            day = rules.case_dates(rec, self._settings()).get("wages_due")
            return day if day and self.today <= day else None
        return day if day and self.today < day else None

    def _grievance_answer(self, ex: Extraction, pre: list):
        if ex.yes_no not in ("yes", "no"):
            return self._fail("checkin_ask", "yesno", pre)
        rec = self.svc.get_request(self.request_id)
        if not rec:
            return self._request_gone(pre)
        bye = P.render("goodbye", self.lang)
        if ex.yes_no == "yes":
            if not self.svc.add_checkin(self.request_id, self._checkin("yes"), None):
                return self._request_gone(pre)
            self.svc.update_case(self.request_id, {"resolved_on": self.today.isoformat()}, "resolved")
            self.wages_unpaid = self.wages_unpaid or ex.work_no_pay
            return self._work_checkin_end(rec, pre + [P.render("case_resolved", self.lang)])
        early = self._early(rec, self.which)
        if early:  # called before the deadline: the law still gives time, nothing is drafted
            self.svc.add_checkin(self.request_id, self._checkin("no", early=True), None)
            key = "still_time_enquiry" if self.which == "enquiry" else "still_time_resolve"
            return self._end(pre + [P.render(key, self.lang, date=P.date_slot(early)), bye])
        rec = self.svc.add_checkin(self.request_id, self._checkin("no"), None)
        if not rec:
            return self._request_gone(pre)
        if self.which == "enquiry":
            resolve = rules.checkin_date(rec, "resolve", self._settings())
            return self._end(pre + [P.render("enquiry_no", self.lang, date=P.date_slot(resolve)), bye])
        rec = self.svc.update_case(self.request_id, {"escalation": {"drafted_on": self.today.isoformat(),
                                                                     "to": "district"}}, "escalation") or rec
        files = self._letter("escalation", rec)
        return self._end(pre + [P.render("resolve_no", self.lang), bye], letter=files)

    def _wages_answer(self, ex: Extraction, pre: list):
        if ex.work_no_pay or ex.pay_no:
            ex.yes_no = "no"  # asked about the wages: "काम मिला पर पैसा नहीं" is a no
        if ex.yes_no not in ("yes", "no"):
            return self._fail("checkin_ask", "yesno", pre)
        rec = self.svc.get_request(self.request_id)
        if not rec:
            return self._request_gone(pre)
        bye = P.render("goodbye", self.lang)
        if ex.yes_no == "yes":
            if not self.svc.add_checkin(self.request_id, self._checkin("yes"), None):
                return self._request_gone(pre)
            self.svc.update_case(self.request_id, {"wages_paid_on": self.today.isoformat()}, "wages_paid")
            return self._end(pre + [P.render("case_resolved", self.lang), bye])
        early = self._early(rec, "wages")
        if early:
            self.svc.add_checkin(self.request_id, self._checkin("no", early=True), None)
            return self._end(pre + [P.render("still_time_wages", self.lang, date=P.date_slot(early)), bye])
        rec = self.svc.add_checkin(self.request_id, self._checkin("no"), None)
        if not rec:
            return self._request_gone(pre)
        files = self._letter("wages", self._note_unpaid_wages(rec))
        return self._end(pre + [P.render("wages_no", self.lang), bye], letter=files)

    def _stop_calls(self, pre: list):
        """'ab call mat karo': no more check-in calls for this receipt. Nothing else changes."""
        self.svc.update_case(self.request_id, {"calls_stopped_on": self.today.isoformat()}, "calls_stopped")
        return self._end(pre + [P.render("calls_stopped", self.lang, union_phone=P.phone_slot(self._union_phone()))],
                         calls_stopped=True)

    def _ask_delete(self, pre: list):
        """Deleting cannot be undone, so it is confirmed by voice first."""
        self.before_delete = self.state
        self.state = "DELETE_CONFIRM"
        q = P.render("delete_confirm", self.lang)
        return self._say(pre + [q], question=q)

    def _s_delete_confirm(self, text, ex: Extraction, pre):
        if ex.yes_no == "yes":
            return self._delete_all()
        if ex.yes_no == "no":
            return self._cancel_delete(pre)
        # anything else counts as a failed try; the second one keeps the data (see _escalate)
        return self._fail("delete_confirm", "yesno", pre)

    def _leave_delete_confirm(self):
        self.failures.pop("delete_confirm", None)
        self.state = self.before_delete or ("CHECKIN_ASK" if self.kind == "checkin" else "REQUEST")
        self.before_delete = None

    def _cancel_delete(self, pre: list):
        """Nothing is deleted; the call goes back to the question it was on."""
        self._leave_delete_confirm()
        q = self._requestion()
        return self._say(pre + [P.render("delete_cancelled", self.lang), q], question=q)

    def _delete_all(self):
        self.svc.delete_phone_data(self.caller_id)
        self.transcript = []
        self.request_id = None
        self.ended, self.state = True, "ENDED"
        return self._response([P.render("data_deleted", self.lang)], listen=False, deleted=True)

    def _on_silence(self):
        if self.silence == 0:
            self.silence = 1
            q = self.last_q or self._requestion()
            return self._say([q], question=q, repeated=True)
        # second silence: end the call. Silence never confirms a delete: go back to where the call
        # was, then end it the way that step would.
        if self.state == "DELETE_CONFIRM":
            self._leave_delete_confirm()
        if self.state == "SHARE":
            return self._finish_share(False, [])
        if self.state == "CALLBACK":
            return self._end([P.render("callback_no", self.lang), P.render("goodbye", self.lang)])
        if self.state in ("GRIEVANCE_OFFER", "REFUSAL_OFFER"):
            return self._decline_drafts([])
        if self.kind == "checkin":
            return self._checkin_unclear_end([])
        self.transcript = []
        if self.channel == "phone":  # a real call: no SMS goes out, so none is promised
            return self._end([P.render("silence_end_phone", self.lang)], deleted=not self.request_id)
        sms = self.svc.add_sms(self.caller_id, P.sms_text("callback", self.lang,
                                                          helpline=self._settings().get("helpline", ""))["text"],
                               "silence")
        return self._end([P.render("silence_end", self.lang)], sms=sms, deleted=not self.request_id)

    def _fail(self, key: str, reason: str, pre: list | None = None, ask_alone: bool = False):
        pre = list(pre or [])
        self.failures[key] = self.failures.get(key, 0) + 1
        self.last_fail = reason
        if self.failures[key] >= 2:
            return self._escalate(key, pre)
        if reason == "confused":
            q, simpler = self._simple_question()
            lead = P.render("confused_lead" if simpler else "repeat_lead", self.lang)
            return self._say(pre + [lead, q], question=q, focus=self.pending if self.state == "ASK" else None)
        if reason == "unclear":
            why = P.render("unclear", self.lang)
        elif reason in ("days_range", "date_past", "date_far", "jobcard_invalid"):
            why = P.render(reason, self.lang)
        elif reason in ("yesno",):
            why = P.render("say_yes_no", self.lang)
        elif reason == "which_field":
            q = P.render("which_field", self.lang)
            return self._say(pre + [q], question=q)
        else:
            why = P.render("not_understood", self.lang)
        if key in FIELDS:
            if ask_alone or self.state != "ASK" or self.pending != key:
                return self._ask(key, pre + [why])
            q = self._question_for(key)
            return self._say(pre + [why, q], question=q, focus=key)
        if key == "request":
            return self._ask("names", pre + [why])
        if reason == "yesno":
            q = self.last_q or self._requestion()
            return self._say(pre + [why, q], question=q)
        q = self.last_q or self._requestion()
        return self._say(pre + [why, q], question=q)

    def _escalate(self, key: str, pre: list):
        if key == "delete_confirm":
            return self._cancel_delete(pre)  # two unclear answers: keep the data
        if key == "consent" and self.last_fail == "confused":
            self.transcript = []  # nothing was agreed, so nothing is kept
            return self._end(pre + [P.render("consent_confused_end", self.lang,
                                             union_phone=P.phone_slot(self._union_phone()))], deleted=True)
        if key == "checkin_ask" and self.last_fail == "confused":
            # The answer stays as it was (nothing sealed); the helper sees "callback requested" and calls.
            if self.request_id and self.svc.get_request(self.request_id):
                self.svc.update_request(self.request_id, {"callback_requested": True})
            return self._end(pre + [P.render("checkin_confused_end", self.lang)])
        if key == "consent":
            self.transcript = []
            if self.channel == "phone":
                return self._end(pre + [P.render("consent_unclear_end_phone", self.lang)], deleted=True)
            sms = self.svc.add_sms(self.caller_id, P.sms_text("callback", self.lang,
                                                              helpline=self._settings().get("helpline", ""))["text"],
                                   "consent_unclear")
            return self._end(pre + [P.render("consent_unclear_end", self.lang)], sms=sms, deleted=True)
        if key == "job_card" and not self.offered_photo and self.channel != "phone":  # no photos on a phone call
            self.offered_photo = True
            self.state = "JOBCARD_PHOTO"
            q = P.render("jobcard_photo_offer", self.lang)
            return self._say(pre + [q], question=q, offer_photo=True, focus="job_card")
        if key == "share":
            return self._finish_share(False, pre)
        if key == "callback":
            return self._end(pre + [P.render("callback_no", self.lang), P.render("goodbye", self.lang)])
        if key == "checkin_ask":
            return self._checkin_unclear_end(pre)
        if key in ("grievance_offer", "refusal_offer"):  # unclear twice: nothing is prepared or sent
            return self._decline_drafts(pre)
        if key == "returning":
            return self._not_returning(pre)
        if key == "returning_new":
            return self._returning_bye(pre)
        if key == "checkin_days":
            return self._log_work(None, pre)
        return self._incomplete(pre, key)

    def _checkin_unclear_end(self, pre: list):
        """v1.5.0: "a union volunteer will call you" is true because the receipt now shows "call back" to the
        helper (the app places no calls by itself). The answer stays as it was: nothing is sealed."""
        if self.request_id and self.svc.get_request(self.request_id):
            self.svc.update_request(self.request_id, {"callback_requested": True})
        return self._end(pre + [P.render("checkin_unclear_end", self.lang)])

    def _repeat_question(self, pre: list):
        """"फिर से बोलिए": the question again, free of charge twice; after that it counts as confusion."""
        key = self._fail_key()
        self.repeats[key] = self.repeats.get(key, 0) + 1
        if self.repeats[key] > 2:
            return self._fail(key, "confused", pre)
        q = self.last_q or self._requestion()
        return self._say(pre + [P.render("repeat_lead", self.lang), q], question=q, repeated=True,
                         focus=self.pending if self.state == "ASK" else None)

    def _simple_question(self) -> tuple[dict, bool]:
        """The question in plainer words if there is a plainer version, else the same question."""
        q = self.last_q or self._requestion()
        simple = self.SIMPLE.get(q.get("key"))
        return (P.render(simple, self.lang), True) if simple else (q, False)

    def _end(self, msgs: list, **extra):
        self.ended, self.state = True, "ENDED"
        resp = self._response(msgs, listen=False, **extra)
        self._flush_transcript()
        return resp

    def _flush_transcript(self):
        if not (self.request_id and self.transcript):
            return
        rec = self.svc.get_request(self.request_id)
        if not rec:  # the caller deleted it ("mera data hatao"): nothing to keep
            return
        try:
            if self.kind == "request":
                self.svc.update_request(self.request_id, {"transcript": list(self.transcript)})
            elif self.kind == "checkin":
                calls = list(rec.get("checkin_transcripts") or [])
                calls.append({"which": self.which, "transcript": list(self.transcript)})
                self.svc.update_request(self.request_id, {"checkin_transcripts": calls})
        except Exception:  # noqa: BLE001
            log.exception("could not save the transcript for %s", self.request_id)

    # ------------------------------------------------------------------ responses
    def _say(self, msgs: list, question: dict | None = None, **extra) -> dict:
        if self.last_step and not self.ended and extra.get("listen", True):
            # the phone line's last step on a Twilio trial: say what this answer decided, then end (no question).
            # A lead into the question ("Sure, here it is again", "Please say yes or no") goes with the question.
            drop = {"repeat_lead", "confused_lead", "say_yes_no", "unclear", "not_understood"}
            return self._out_of_steps([m for m in msgs if m is not question and m.get("key") not in drop], extra)
        if question is not None:
            self.last_q = question
        return self._response(msgs, **extra)

    def public_fields(self) -> dict:
        f = self.f
        d = f["start_date"]
        return {
            "names": [{"name": n["name"], "roman": n["name"] if is_latin(n["name"]) else to_roman(n["name"]),
                       "rel": n.get("rel"), "rel_en": P.REL_EN.get(n.get("rel") or "", ""),
                       # the relation in the call's language ("భార్య", not "पत्नी", on a Telugu call)
                       "rel_local": P.REL.get(self.lang, {}).get(n.get("rel") or "", n.get("rel"))} for n in f["names"]],
            "job_card": f["job_card"],
            "job_card_groups": P.job_card_groups(f["job_card"]) if f["job_card"] else [],
            "job_card_photo": bool(f["job_card_photo"]),
            "card_held": self._held(),  # v1.6.0: the card is with the panchayat (or someone else)
            "village": f["village"],
            "village_roman": (f["village"] if is_latin(f["village"]) else to_roman(f["village"])) if f["village"]
            else None,
            "start_date": d.isoformat() if d else None,
            "start_date_hi": f"{d.day} {P.HI_MONTHS[d.month - 1]} {d.year}, {P.HI_WEEKDAYS[d.weekday()]}" if d else None,
            # the same date in the call's language (Hindi, Odia, Telugu or Kannada), for the screen
            "start_date_local": f"{P.date_text(d, self.lang, with_year=True)}, {P.weekday_text(d, self.lang)}"
            if d else None,
            "start_date_en": f"{P.EN_WEEKDAYS[d.weekday()][:3]}, {d.day} {P.EN_MONTHS[d.month - 1][:3]} {d.year}"
            if d else None,
            "days": f["days"],
            "phone": self.caller_id,
        }

    def _free_date(self, state: str | None, settings: dict) -> date:
        """A start date for the sample replies that is outside every farm-season pause, so the happy
        path stays a happy path on any day of the year (e.g. on 13 December, when 15 Dec - 5 Jan is a
        sample Bihar pause). Prefers the day after tomorrow, then tomorrow, then later days."""
        t = self.today
        for k in [2, 1] + list(range(3, rules.START_WINDOW_DAYS + 1)):
            cand = t + timedelta(days=k)
            if not rules.pause_window(state, cand, settings):
                return cand
        return t + timedelta(days=2)

    def _paused_date(self, state: str | None, settings: dict) -> date | None:
        """The first date in the next 60 days that falls inside a pause, for the pause demo."""
        for k in range(1, rules.START_WINDOW_DAYS + 1):
            cand = self.today + timedelta(days=k)
            if rules.pause_window(state, cand, settings):
                return cand
        return None

    def suggestions(self) -> list[dict]:
        """Tap-to-send sample replies for helpers and demos (they go through the same pipeline). Each language
        gets its own samples, so a tap never puts another language's words into the call."""
        settings = self._settings()
        lang = self.lang if self.lang in SAMPLES else "hi"
        st = rules.state_from_job_card(self.f.get("job_card")) or rules.default_state_for(lang, settings)
        d = self._free_date(SAMPLE_STATE[lang], settings)  # the sample request carries this language's job card
        d_cur = self._free_date(st, settings)              # for "from which date?" with the card said so far
        paused = self._paused_date(st, settings)
        sm = SAMPLES[lang]
        yes, no = sm["yes"], sm["no"]
        s = self.state
        if s == "CHECKIN_ASK" and self.which in ("before", "due"):
            return [yes, no, sm["refused"]]
        if s in ("CONSENT", "FIELD_CONFIRM", "SHARE", "CALLBACK", "JOBCARD_PHOTO", "CHECKIN_ASK", "DELETE_CONFIRM",
                 "PAUSE_OFFER", "GRIEVANCE_OFFER", "REFUSAL_OFFER", "RETURNING", "RETURNING_NEW"):
            return [yes, no]
        if s == "REQUEST":
            return [dict(c, text=c["text"].format(**_date_words(d, lang))) for c in sm["request"]]
        if s == "ASK":
            fld = self.pending
            if fld == "start_date":
                out = [dict(sm["date"], text=sm["date"]["text"].format(**_date_words(d_cur, lang))), sm["next_monday"]]
                if paused:
                    out.append(dict(sm["date"], text=sm["date"]["text"].format(**_date_words(paused, lang)),
                                    en="date in farm pause"))
                return out
            return list(sm.get(fld, []))
        if s == "READBACK":
            return [yes, sm["no_days"], no]
        if s == "WHICH_WRONG":
            return list(sm["which"])
        if s == "ANYTHING_ELSE":
            return [no, yes]
        if s == "CHECKIN_DAYS":
            return [sm["worked"]]
        return []

    def _response(self, msgs: list, listen: bool = True, **extra) -> dict:
        msgs = [m for m in msgs if m]
        for m in msgs:
            self._log("agent", m["text"], m)
        resp: dict[str, Any] = {
            "call_id": self.id,
            "kind": self.kind,
            "state": self.state,
            "lang": self.lang,
            "agent": msgs,
            "fields": self.public_fields(),
            "missing": self._missing() if self.kind == "request" else [],
            "focus": extra.pop("focus", None),
            "ended": self.ended,
            "listen": listen and not self.ended,
            "request_id": self.request_id,
            "suggestions": [] if self.ended else self.suggestions(),
            "extractor": self.extractor,
        }
        resp.update(extra)
        return resp
