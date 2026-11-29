"""The voice call, as a state machine.

Request call:  CONSENT -> REQUEST -> (ASK field)* -> READBACK -> [WHICH_WRONG -> ASK -> FIELD_CONFIRM ->
               ANYTHING_ELSE]* -> [PAUSE_OFFER] -> proof (SHARE) -> deadline -> end
Check-in call: CHECKIN_ASK -> [CHECKIN_DAYS] -> end

Every turn returns the agent's lines plus what the screen should show. The screen is only
for helpers and demos; everything can be done by voice.
"""
from __future__ import annotations

import re
import uuid
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Any, Callable

from . import prompts as P
from . import rules
from .nlu.extract import Extraction, extract
from .nlu.translit import is_latin, to_roman

FIELDS = ["names", "job_card", "village", "start_date", "days"]
SARVAM_LANG = {"hi-IN": "hi", "en-IN": "hi", "mai-IN": "hi", "od-IN": "od"}


@dataclass
class Services:
    now: Callable[[], datetime]
    settings: Callable[[], dict]
    next_receipt_id: Callable[[], str]
    save_request: Callable[[dict], None]
    update_request: Callable[[str, dict], None]
    get_request: Callable[[str], dict | None]
    delete_phone_data: Callable[[str], int]
    add_sms: Callable[[str, str, str], dict]
    make_application: Callable[[dict], dict]
    make_allowance: Callable[[dict], dict]
    llm_extract: Callable[..., dict | None] | None = None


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
    which: str | None = None         # check-in: "before" | "due"
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    state: str = "CONSENT"
    f: dict = field(default_factory=lambda: {"names": [], "job_card": None, "job_card_photo": None,
                                             "village": None, "start_date": None, "days": None})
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

    # ------------------------------------------------------------------ public API
    def start(self) -> dict:
        if self.kind == "checkin":
            rec = self.svc.get_request(self.request_id or "")
            if not rec:
                raise ValueError("unknown request")
            self.lang = rec.get("lang") or self.lang
            self.caller_id = rec.get("phone") or self.caller_id
            self.state = "CHECKIN_ASK"
            q = P.render("checkin_intro", self.lang, rid=P.receipt_slot(rec["id"]))
            return self._say([q], question=q)
        self.state = "CONSENT"
        q = P.render("consent", self.lang)
        return self._say([q], question=q)

    def turn(self, text: str | None, confidence: float | None = None, peak: float | None = None,
             event: str | None = None, stt_lang: str | None = None, stt_prob: float | None = None) -> dict:
        if self.ended:
            return self._response([], listen=False)
        if event == "no_speech":
            return self._on_silence()
        self.silence = 0
        text = (text or "").strip()
        unclear = (event == "unclear" or not text
                   or (confidence is not None and 0 < confidence < 0.35)
                   or (peak is not None and 0 <= peak < 0.008 and len(text) < 4))
        if unclear:
            self._log("caller", text or "…")
            return self._fail(self._fail_key(), "unclear")

        ex = extract(text, self.today, target=self._target())
        pre: list[dict] = []

        # language: Odia script / Sarvam's language id switch the prompts
        detected = ex.script_lang
        if stt_lang:
            if stt_lang in SARVAM_LANG and (stt_prob is None or stt_prob >= 0.6):
                detected = SARVAM_LANG[stt_lang] if detected in (None, "latin", "hi", "od") else detected
            elif stt_lang not in SARVAM_LANG and stt_prob is not None and stt_prob >= 0.8 and len(text) > 6:
                detected = "other"
        if detected == "other":
            self._log("caller", text)
            m = P.render("unsupported_language", self.lang, union_phone=P.phone_slot(self._union_phone()))
            return self._say([m, self.last_q] if self.last_q else [m], question=self.last_q)
        if detected in ("hi", "od") and detected != self.lang:
            self.lang = detected
            pre.append(P.render("lang_switched", self.lang))

        if ex.delete_request:
            self._log("caller", text)
            return self._delete_all()
        if ex.sensitive:
            self._log("caller", redact(text))
            return self._say(pre + [P.render("sensitive", self.lang), self._requestion()], question=self.last_q)

        self._log("caller", text)
        handler = getattr(self, f"_s_{self.state.lower()}", None)
        if handler is None:
            return self._response(pre, listen=False)
        return handler(text, ex, pre)

    def photo_uploaded(self, path: str) -> dict:
        self.f["job_card_photo"] = path
        if not self.f.get("job_card"):
            self.f["job_card"] = None
        self._log("caller", "[job card photo]")
        msg = P.render("photo_received", self.lang)
        if self.correction:
            return self._confirm_fields(["job_card"], [msg])
        return self._after_collect([msg])

    def set_language(self, lang: str) -> dict:
        if lang not in ("hi", "od"):
            lang = "hi"
        self.lang = lang
        q = self._requestion()
        return self._say([P.render("lang_switched", lang), q], question=q)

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
        if not (self.f["job_card"] or self.f["job_card_photo"]):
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
            return P.render("consent", self.lang)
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
            return P.render("checkin_intro", self.lang, rid=P.receipt_slot(self.request_id or ""))
        if s == "CHECKIN_DAYS":
            return P.render("checkin_ask_days", self.lang)
        return self.last_q or P.render("say_yes_no", self.lang)

    # ------------------------------------------------------------------ extraction
    def _extract_fields(self, text: str, ex: Extraction, target: str | None) -> Extraction:
        """Rules first; if an LLM is configured, its values win and rules fill the gaps."""
        if not self.svc.llm_extract:
            return ex
        try:
            data = self.svc.llm_extract(text=text, target=target, today=self.today, lang=self.lang)
        except Exception:  # noqa: BLE001 - LLM problems must never break the call
            data = None
        if not data:
            return ex
        self.extractor = "llm"
        if data.get("names"):
            ex.names = [{"name": n.get("name"), "rel": n.get("rel")} for n in data["names"] if n.get("name")]
        if data.get("job_card"):
            jc = str(data["job_card"]).upper().replace(" ", "")
            ex.job_card = jc if rules.valid_job_card(jc) else ex.job_card
            ex.job_card_heard = ex.job_card_heard or data["job_card"]
        if data.get("village"):
            ex.village = data["village"]
        if data.get("start_date"):
            try:
                ex.start_date = date.fromisoformat(data["start_date"])
            except ValueError:
                pass
        if data.get("days") is not None:
            try:
                ex.days = int(data["days"])
            except (TypeError, ValueError):
                pass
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
        if errors:
            fld, err = errors[0]
            return self._fail(fld, err, pre, ask_alone=True)
        if not applied:
            if ex.off_topic:
                m = P.render("off_topic", self.lang, union_phone=P.phone_slot(self._union_phone()))
                return self._ask("names", pre + [m])
            return self._ask("names", pre + [P.render("not_understood", self.lang)])
        return self._after_collect(pre)

    def _s_ask(self, text, ex: Extraction, pre):
        fld = self.pending
        ex = self._extract_fields(text, ex, fld)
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
            return self._ask("start_date", pre + [P.render("farm_pause_no", self.lang)], correction=True)
        return self._fail("pause_offer", "yesno", pre)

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
        if ex.yes_no == "yes" or (ex.days and ex.yes_no != "no"):
            if ex.days and not rules.check_days(ex.days):
                return self._log_work(ex.days, pre)
            self.state = "CHECKIN_DAYS"
            q = P.render("checkin_ask_days", self.lang)
            return self._say(pre + [q], question=q)
        if ex.yes_no == "no":
            return self._no_work(pre)
        return self._fail("checkin_ask", "yesno", pre)

    def _s_checkin_days(self, text, ex: Extraction, pre):
        if ex.days and not rules.check_days(ex.days):
            return self._log_work(ex.days, pre)
        return self._fail("checkin_days", "not_understood", pre)

    # ------------------------------------------------------------------ flow pieces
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
                        jobcard=P.job_card_slot(self.f["job_card"], bool(self.f["job_card_photo"])))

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

    def _after_confirm(self, pre: list):
        self.correction = False
        state_name = rules.state_from_job_card(self.f["job_card"]) or self._settings().get("default_state")
        if not self.pause_cleared:
            w = rules.pause_window(state_name, self.f["start_date"], self._settings())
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
        state_name = rules.state_from_job_card(self.f["job_card"]) or self._settings().get("default_state")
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
            "due_date": rules.due_date(now.date(), start).isoformat() if start else None,
            "shared_with_union": False,
            "callback_requested": False,
            "transcript": list(self.transcript),
            "extractor": self.extractor,
            "incomplete_reason": reason,
            "call_id": self.id,
        }
        return rec

    def _proof(self, pre: list):
        rec = self._record("waiting")
        self.svc.save_request(rec)
        self.request_id = rec["id"]
        files = self.svc.make_application(rec) or {}
        if files:
            self.svc.update_request(rec["id"], files)
            rec.update(files)
        self.state = "SHARE"
        proof = P.render("proof", self.lang, rid=P.receipt_slot(rec["id"]))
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
        msgs.append(P.render("goodbye", self.lang))
        return self._end(pre + msgs, shared=share)

    def _incomplete(self, pre: list, reason: str):
        rec = self._record("incomplete", reason)
        self.svc.save_request(rec)
        self.request_id = rec["id"]
        self.state = "CALLBACK"
        q = P.render("incomplete", self.lang, rid=P.receipt_slot(rec["id"]))
        return self._say(pre + [q], question=q, receipt=rec, checkpoint_audio=True)

    def _log_work(self, n: int | None, pre: list):
        rec = self.svc.get_request(self.request_id) or {}
        checkins = list(rec.get("checkins") or [])
        checkins.append({"t": self.svc.now().isoformat(timespec="seconds"), "which": self.which, "answer": "yes",
                         "days": n})
        self.svc.update_request(self.request_id, {"status": "work_given", "days_worked": n, "checkins": checkins})
        m = P.render("checkin_logged", self.lang, n=P.days_slot(n)) if n else P.render("checkin_logged_unknown",
                                                                                         self.lang)
        return self._end(pre + [m, P.render("goodbye", self.lang)])

    def _no_work(self, pre: list):
        rec = self.svc.get_request(self.request_id) or {}
        checkins = list(rec.get("checkins") or [])
        checkins.append({"t": self.svc.now().isoformat(timespec="seconds"), "which": self.which, "answer": "no"})
        due = date.fromisoformat(rec["due_date"])
        if self.which == "due":
            rec2 = dict(rec, status="overdue", checkins=checkins)
            files = self.svc.make_allowance(rec2) or {}
            self.svc.update_request(self.request_id, {"status": "overdue", "checkins": checkins, **files})
            m = P.render("checkin_no_due", self.lang, union_phone=P.phone_slot(self._union_phone()),
                         block_phone=P.phone_slot(self._block_phone()))
            return self._end(pre + [m, P.render("goodbye", self.lang)], allowance=files)
        self.svc.update_request(self.request_id, {"checkins": checkins})
        m = P.render("checkin_no_early", self.lang, due=P.date_slot(due))
        return self._end(pre + [m, P.render("goodbye", self.lang)])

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
        # second silence: end the call
        if self.state == "SHARE":
            return self._finish_share(False, [])
        if self.state == "CALLBACK":
            return self._end([P.render("callback_no", self.lang), P.render("goodbye", self.lang)])
        if self.kind == "checkin":
            return self._end([P.render("checkin_unclear_end", self.lang)])
        sms = self.svc.add_sms(self.caller_id, P.sms_text("callback", self.lang,
                                                          helpline=self._settings().get("helpline", ""))["text"],
                               "silence")
        self.transcript = []
        return self._end([P.render("silence_end", self.lang)], sms=sms, deleted=not self.request_id)

    def _fail(self, key: str, reason: str, pre: list | None = None, ask_alone: bool = False):
        pre = list(pre or [])
        self.failures[key] = self.failures.get(key, 0) + 1
        if self.failures[key] >= 2:
            return self._escalate(key, pre)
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
        if key == "consent":
            sms = self.svc.add_sms(self.caller_id, P.sms_text("callback", self.lang,
                                                              helpline=self._settings().get("helpline", ""))["text"],
                                   "consent_unclear")
            self.transcript = []
            return self._end(pre + [P.render("consent_unclear_end", self.lang)], sms=sms, deleted=True)
        if key == "job_card" and not self.offered_photo:
            self.offered_photo = True
            self.state = "JOBCARD_PHOTO"
            q = P.render("jobcard_photo_offer", self.lang)
            return self._say(pre + [q], question=q, offer_photo=True, focus="job_card")
        if key == "share":
            return self._finish_share(False, pre)
        if key == "callback":
            return self._end(pre + [P.render("callback_no", self.lang), P.render("goodbye", self.lang)])
        if key == "checkin_ask":
            return self._end(pre + [P.render("checkin_unclear_end", self.lang)])
        if key == "checkin_days":
            return self._log_work(None, pre)
        return self._incomplete(pre, key)

    def _end(self, msgs: list, **extra):
        self.ended, self.state = True, "ENDED"
        resp = self._response(msgs, listen=False, **extra)
        self._flush_transcript()
        return resp

    def _flush_transcript(self):
        if self.request_id and self.kind == "request" and self.transcript:
            try:
                self.svc.update_request(self.request_id, {"transcript": list(self.transcript)})
            except Exception:  # noqa: BLE001
                pass
        elif self.request_id and self.kind == "checkin" and self.transcript:
            rec = self.svc.get_request(self.request_id) or {}
            calls = list(rec.get("checkin_transcripts") or [])
            calls.append({"which": self.which, "transcript": list(self.transcript)})
            self.svc.update_request(self.request_id, {"checkin_transcripts": calls})

    # ------------------------------------------------------------------ responses
    def _say(self, msgs: list, question: dict | None = None, **extra) -> dict:
        if question is not None:
            self.last_q = question
        return self._response(msgs, **extra)

    def public_fields(self) -> dict:
        f = self.f
        d = f["start_date"]
        return {
            "names": [{"name": n["name"], "roman": n["name"] if is_latin(n["name"]) else to_roman(n["name"]),
                       "rel": n.get("rel"), "rel_en": P.REL_EN.get(n.get("rel") or "", "")} for n in f["names"]],
            "job_card": f["job_card"],
            "job_card_groups": P.job_card_groups(f["job_card"]) if f["job_card"] else [],
            "job_card_photo": bool(f["job_card_photo"]),
            "village": f["village"],
            "village_roman": (f["village"] if is_latin(f["village"]) else to_roman(f["village"])) if f["village"]
            else None,
            "start_date": d.isoformat() if d else None,
            "start_date_hi": f"{d.day} {P.HI_MONTHS[d.month - 1]} {d.year}, {P.HI_WEEKDAYS[d.weekday()]}" if d else None,
            "start_date_en": f"{P.EN_WEEKDAYS[d.weekday()][:3]}, {d.day} {P.EN_MONTHS[d.month - 1][:3]} {d.year}"
            if d else None,
            "days": f["days"],
            "phone": self.caller_id,
        }

    def suggestions(self) -> list[dict]:
        """Tap-to-send sample replies for helpers and demos (they go through the same pipeline)."""
        t = self.today
        d = t + timedelta(days=2)
        hi_date = f"{d.day} {P.HI_MONTHS[d.month - 1]}"
        od_date = f"{d.day} {P.OD_MONTHS[d.month - 1]}"
        paused = t + timedelta(days=1)
        for k in range(1, 60):
            cand = t + timedelta(days=k)
            st = rules.state_from_job_card(self.f.get("job_card")) or self._settings().get("default_state")
            if rules.pause_window(st, cand, self._settings()):
                paused = cand
                break
        hi_paused = f"{paused.day} {P.HI_MONTHS[paused.month - 1]} से"
        yes, no = ({"text": "ହଁ", "en": "yes"}, {"text": "ନା", "en": "no"}) if self.lang == "od" else (
            {"text": "हाँ", "en": "yes"}, {"text": "ना", "en": "no"})
        s = self.state
        if s in ("CONSENT", "FIELD_CONFIRM", "SHARE", "CALLBACK", "JOBCARD_PHOTO", "CHECKIN_ASK"):
            return [yes, no]
        if s == "PAUSE_OFFER":
            return [yes, no]
        if s == "REQUEST":
            if self.lang == "od":
                return [{"text": f"ମୋ ନାମ ରମେଶ, ଜବ୍ କାର୍ଡ ନମ୍ବର OR 12 004 019 003 ସ୍ଲାସ 56, ମୋ ସ୍ତ୍ରୀ ସୁନୀତା, {od_date} ରୁ "
                                 "14 ଦିନ କାମ ଦରକାର।", "en": "full request (Odia)"}]
            return [
                {"text": f"मैं रमेश हूँ, मेरा जॉब कार्ड नंबर BH 05 002 014 001 बटा 245 है। मुझे और मेरी पत्नी सुनीता को "
                         f"{hi_date} से 14 दिन काम चाहिए।", "en": "full request (Hindi)"},
                {"text": f"Main Ramesh hoon, job card BH 05 002 014 001 slash 245, gaon Rampur, {d.day} "
                         f"{P.EN_MONTHS[d.month - 1]} se chaudah din kaam chahiye.", "en": "full request (Hinglish)"},
                {"text": "हमार नाम रमेश ह, हमरा के काम चाहीं", "en": "Bhojpuri, partial"},
            ]
        if s == "ASK":
            fld = self.pending
            opts = {
                "names": [{"text": "मैं रमेश हूँ", "en": "I am Ramesh"}, {"text": "रमेश और सुनीता", "en": "two names"}],
                "job_card": [{"text": "BH 05 002 014 001 बटा 245", "en": "job card"},
                             {"text": "पता नहीं", "en": "don't know"}],
                "village": [{"text": "रामपुर", "en": "Rampur"}, {"text": "ରାମପୁର", "en": "Rampur (Odia)"}],
                "start_date": [{"text": f"{hi_date} से", "en": "a date"}, {"text": "अगले सोमवार से", "en": "next Monday"},
                               {"text": hi_paused, "en": "date in farm pause"}],
                "days": [{"text": "14 दिन", "en": "14 days"}, {"text": "पंद्रह", "en": "fifteen"}],
            }
            return opts.get(fld, [])
        if s == "READBACK":
            return [yes, {"text": "ना, पंद्रह दिन", "en": "no, 15 days"}, no]
        if s == "WHICH_WRONG":
            return [{"text": "दिन गलत है", "en": "days are wrong"}, {"text": "गाँव गलत है", "en": "village is wrong"},
                    {"text": "कुछ नहीं", "en": "nothing"}]
        if s == "ANYTHING_ELSE":
            return [{"text": "नहीं", "en": "no"}, yes]
        if s == "CHECKIN_DAYS":
            return [{"text": "10 दिन", "en": "10 days"}]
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
