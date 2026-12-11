"""Plain-code validation and deadline rules (the LLM, when used, only extracts).

The deadlines come from the VB-G RAM G Act, 2025 and the VB-G RAM G Grievance Redressal Rules, 2026.
States fill in details (forms, who hears appeals, holidays), so the letters they drive are drafts for
the union or a lawyer to check."""
from __future__ import annotations

import re
from datetime import date, timedelta

from .nlu.lexicon import STATE_CODES

JOB_CARD_RE = re.compile(r"^[A-Z]{2}(-\d{1,6}){1,6}(/\d{1,6})?$")
MAX_DAYS = 125          # days of work guaranteed per household per year
START_WINDOW_DAYS = 60  # start date must be within the next 60 days
WORK_DUE_DAYS = 15      # work is due within 15 days of the request (Sec. 11(1))

# After the due date: every other clock in the Act
ALLOWANCE_PAY_DAYS = 15     # Sec. 11(5): the allowance is paid within 15 days of becoming due
ALLOWANCE_QUARTER_DAYS = 30 # Sec. 11(2): at least a quarter of the wage rate for the first 30 days, at least half after
ENQUIRY_WORKING_DAYS = 7    # Sch. I para 28(c): enquiry and disposal within 7 working days of the grievance
RESOLVE_DAYS = 15           # Sch. I para 28(d), (l): resolved within 15 days, else escalated automatically
APPEAL_DAYS = 45            # Sch. I para 28(j): an appeal is filed within 45 days of the order
APPEAL_DECIDE_DAYS = 30     # Sch. I para 28(k): and decided within 30 days of being received
WAGE_DAYS = 15              # Sch. II para 6(1): wages within 15 days of the muster roll closing,
WAGE_COMP_AFTER = 16        # ... then compensation for each day of delay beyond the 16th day
WAGE_COMP_RATE = 0.0005     # ... at 0.05% of the unpaid wages per day
CHECKIN_KINDS = ("before", "due", "enquiry", "resolve", "wages")

DEFAULT_SETTINGS = {
    "default_state": "Bihar",
    "caller_id": "+91 90000 00001",
    "helpline": "1800 000 0000",
    "union": {"name": "Gram Mazdoor Sangathan (sample)", "phone": "1800 123 0000"},
    "block_office": {"name": "Block Programme Office (sample)", "phone": "1800 456 0000"},
    # v1.6.0: who hands over the printed papers, where and when (said at the end of a call when filled in), and the
    # weekly grievance day (Sch. I para 28(a)): 0 = Monday ... 6 = Sunday, None = not set.
    "helper": {"name": "", "place": "", "hours": ""},
    "grievance_day": None,
    # v1.6.0: greet a caller who already has a receipt by name (after a name check): "phone" = the phone line only,
    # "all" = the call screen too (for a demo: it uses the caller ID typed there), "off" = never.
    "greet_returning": "phone",
    "public_url": "",  # where phones reach this app, for the QR code on receipts (e.g. a tunnel address)
    # Daily wage rate for unskilled work: VB-G RAM G notification of 30 Jun 2026, from 1 Jul 2026. Check before use.
    "wage_rates": {"Bihar": 300, "Jharkhand": 300, "Odisha": 300, "Andhra Pradesh": 312, "Telangana": 308,
                   "Karnataka": 382},
    # Days that are not working days for the 7-working-day clock, besides Sundays. MM-DD repeats every year,
    # YYYY-MM-DD is one day. SAMPLE: national holidays only; add the state's notified list.
    "holidays": {
        "Bihar": ["01-26", "08-15", "10-02", "12-25"],
        "Jharkhand": ["01-26", "08-15", "10-02", "12-25"],
        "Odisha": ["01-26", "08-15", "10-02", "12-25"],
        "Andhra Pradesh": ["01-26", "08-15", "10-02", "12-25"],
        "Telangana": ["01-26", "08-15", "10-02", "12-25"],
        "Karnataka": ["01-26", "08-15", "10-02", "12-25"],
    },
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
        "Andhra Pradesh": [
            {"from": "07-01", "to": "08-15", "label": "Paddy transplanting — SAMPLE dates, not official"},
            {"from": "03-15", "to": "04-15", "label": "Rabi harvest — SAMPLE dates, not official"},
        ],
        "Telangana": [
            {"from": "07-01", "to": "08-15", "label": "Paddy transplanting — SAMPLE dates, not official"},
            {"from": "03-15", "to": "04-15", "label": "Rabi harvest — SAMPLE dates, not official"},
        ],
        "Karnataka": [
            {"from": "06-15", "to": "07-31", "label": "Kharif sowing — SAMPLE dates, not official"},
            {"from": "10-15", "to": "11-15", "label": "Kharif harvest — SAMPLE dates, not official"},
        ],
    },
}
STATES = tuple(DEFAULT_SETTINGS["pause_windows"])
# Settings that hold one entry per state: a saved copy keeps its states and gains any state added later.
PER_STATE = ("wage_rates", "holidays", "pause_windows")
# For a call without a job card, the state comes from the call's language (a Telugu call is not filed under
# Bihar): the helper's default state if it speaks that language, else the first one listed here.
LANG_STATES = {"od": ("Odisha",), "te": ("Andhra Pradesh", "Telangana"), "kn": ("Karnataka",)}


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


VB_G_RAM_G_COMMENCEMENT = date(2026, 7, 1)


def due_date(recorded: date, start: date) -> date:
    """Section 11(1) and Schedule II paragraph 3(1): 15 days from the later trigger."""
    return max(recorded, start) + timedelta(days=WORK_DUE_DAYS)


def stamped_on(rec: dict) -> date | None:
    """v1.6.0: the date on the panchayat's (or the block office's) dated receipt, once a helper enters it."""
    return _d(((rec.get("case") or {}).get("application") or {}).get("stamped_on"))


def card_added(rec: dict) -> dict:
    """v1.6.0 item 7: the job card number a helper added later (its own sealed line), for a receipt saved while the
    mukhiya or someone else held the card. Empty if none."""
    return (rec.get("case") or {}).get("card_added") or {}


def job_card_of(rec: dict) -> str | None:
    """The receipt's job card: the one said on the call, else the one a helper added later."""
    return rec.get("job_card") or card_added(rec).get("job_card")


def has_clock(rec: dict) -> bool:
    """Has the 15-day clock started for this receipt? Not for an incomplete one, except one saved while the card
    was held, once its number has been added."""
    if card_added(rec).get("due_date"):
        return True
    return bool(rec.get("due_date")) and not rec.get("incomplete_reason") and rec.get("status") != "incomplete"


def effective_due(rec: dict) -> date | None:
    """Compute the operational deadline without modifying the original sealed deadline."""
    if not has_clock(rec):
        return None
    start, st = _d(rec.get("start_date")), stamped_on(rec)
    received = st or _d(rec.get("created_at"))
    if received and start and received >= VB_G_RAM_G_COMMENCEMENT:
        return due_date(received, start)
    return _d(card_added(rec).get("due_date")) or _d(rec.get("due_date"))


def work_late(rec: dict, day: date) -> bool:
    """v1.6.1: is the work late on `day`? Once the due date has passed, or on the due date itself after the worker said
    "no work" on that day's call. Before that, no letter may say "no work by <due date>" or ask for the allowance
    (Sec. 11(1), 11(2)): a refused application before its due date is a complaint about the refusal only."""
    due = effective_due(rec)
    if not due:
        return False
    return day > due or (day == due and confirmed_no_work(rec, due))


def confirmed_no_work(rec: dict, due: date) -> bool:
    if rec.get("status") != "overdue":
        return False
    checks = [c for c in rec.get("checkins", []) if c.get("which") == "due" and not c.get("early")]
    return not checks or (checks[-1].get("answer") == "no" and (_d(checks[-1].get("t")) or date.min) >= due)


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
        if k in PER_STATE and isinstance(v, dict):
            out[k] = {**DEFAULT_SETTINGS[k], **v}  # settings saved before a state was added still get it
        else:
            out[k] = v
    return out


def default_state_for(lang: str | None, settings: dict) -> str:
    default = settings.get("default_state") or DEFAULT_SETTINGS["default_state"]
    states = LANG_STATES.get(lang or "")
    if not states or default in states:
        return default
    return states[0]


# ---------------------------------------------------------------- the Act's other clocks
def holidays(state: str | None, settings: dict, years) -> set[date]:
    out: set[date] = set()
    for item in (settings.get("holidays") or {}).get(state or "", []):
        try:
            parts = [int(x) for x in str(item).split("-")]
            if len(parts) == 3:
                out.add(date(*parts))
            elif len(parts) == 2:
                out.update(date(y, parts[0], parts[1]) for y in years)
        except ValueError:
            continue
    return out


def add_working_days(start: date, n: int, state: str | None, settings: dict) -> date:
    """The day that is n working days after start. Sundays and the state's listed holidays don't count."""
    off = holidays(state, settings, range(start.year, start.year + 2))
    d, left = start, n
    while left > 0:
        d += timedelta(days=1)
        if d.weekday() != 6 and d not in off:
            left -= 1
    return d


def work_end_estimate(start: date, days_worked: int) -> date:
    """The last day of work if it ran from the start date with Sundays off: an estimate of when the
    muster roll closed, until a helper enters the real date."""
    d, left = start, max(1, int(days_worked or 1))
    while True:
        if d.weekday() != 6:
            left -= 1
            if left == 0:
                return d
        d += timedelta(days=1)


def allowance_estimate(rec: dict, settings: dict) -> dict | None:
    """Sec. 11(2): the least allowance for the days asked for, if none of them gets work: a quarter of the state's
    wage rate a day for the first 30 days, half after that. It assumes no allowance was paid earlier in the financial
    year, so it is a floor for the union to check, never a promise. None if the days or the wage rate are unknown."""
    try:
        days = int(rec.get("days") or 0)
        rate = float((settings.get("wage_rates") or {}).get(rec.get("state") or "", 0) or 0)
    except (TypeError, ValueError):
        return None
    if days <= 0 or rate <= 0:
        return None
    q = min(days, ALLOWANCE_QUARTER_DAYS)
    h = days - q
    quarter, half = q * rate / 4, h * rate / 2
    return {"days": days, "rate": rate, "quarter_days": q, "half_days": h, "quarter": quarter, "half": half,
            "amount": quarter + half}


def wage_compensation(unpaid: float, days_late: int) -> float:
    """Sch. II para 6(1): 0.05% of the unpaid wages for each day of delay beyond the 16th day."""
    return round(max(0, days_late) * WAGE_COMP_RATE * max(0.0, unpaid), 2)


def wage_delay(closed: date | None, reported: date | None) -> dict | None:
    """v1.7.0: the days that earn compensation, with the dates counted, so a letter can show its working.
    Sch. II para 6(1): wages within fifteen days *from* the closing date (the closing day itself is not counted,
    General Clauses Act s. 9), so day 16 is closed + 16; compensation runs for each day of delay *beyond* it, from
    closed + 17 up to and including the day the delay was reported. Closing 31 Dec, reported 25 Jan: 17-25 Jan,
    9 days. (Counting the closing day as day 1 would give 10 days: the department's own calculation decides.)"""
    if not closed or not reported:
        return None
    first = closed + timedelta(days=WAGE_COMP_AFTER + 1)
    days = max(0, (reported - closed).days - WAGE_COMP_AFTER)
    return {"day16": closed + timedelta(days=WAGE_COMP_AFTER), "first": first if days else None,
            "last": reported if days else None, "days": days}


def _d(iso: str | None) -> date | None:
    try:
        return date.fromisoformat(str(iso)[:10]) if iso else None
    except ValueError:
        return None


def case_dates(rec: dict, settings: dict) -> dict:
    """The date of every clock that has started for this receipt."""
    case = rec.get("case") or {}
    out: dict[str, date] = {}
    due = effective_due(rec)
    if not due:
        return out
    out["before"] = due - timedelta(days=5)
    out["due"] = due
    filed = _d((case.get("grievance") or {}).get("filed_on"))
    if rec.get("status") != "work_given" and (confirmed_no_work(rec, due) or (filed and filed >= due)):
        out["allowance"] = due + timedelta(days=ALLOWANCE_PAY_DAYS)
    if filed:
        out["grievance"] = filed
        out["enquiry"] = add_working_days(filed, ENQUIRY_WORKING_DAYS, rec.get("state"), settings)
        out["resolve"] = filed + timedelta(days=RESOLVE_DAYS)
    order = _d((case.get("order") or {}).get("on"))
    if order:
        out["order"] = order
        out["appeal"] = order + timedelta(days=APPEAL_DAYS)  # Sch. I para 28(j): the last day to FILE the appeal
        appeal_filed = _d((case.get("appeal") or {}).get("filed_on"))
        if appeal_filed:  # v1.7.0: Sch. I para 28(k): decided within 30 days of being received
            out["appeal_filed"] = appeal_filed
            out["appeal_decision"] = appeal_filed + timedelta(days=APPEAL_DECIDE_DAYS)
    if rec.get("status") == "work_given":
        closed = _d((case.get("wages") or {}).get("muster_closed_on"))
        start = _d(rec.get("start_date"))
        if not closed and start:
            closed = work_end_estimate(start, rec.get("days_worked") or rec.get("days") or 1)
        if closed:
            out["muster_closed"] = closed
            out["wages_due"] = closed + timedelta(days=WAGE_DAYS)
            out["wages"] = closed + timedelta(days=WAGE_COMP_AFTER + 1)  # the first day compensation runs
    return out


def checkin_date(rec: dict, which: str, settings: dict) -> date | None:
    """When the check-in call for this step is due."""
    return case_dates(rec, settings).get(which)


def case_steps(rec: dict, settings: dict, today: date) -> list[dict]:
    """Every deadline that applies to this receipt, in order, with the rule behind it.
    outcome: "ok" (the law was met or the step is done), "missed", or None (still open)."""
    if not has_clock(rec):
        return []
    case = rec.get("case") or {}
    dates = case_dates(rec, settings)
    answers = {}
    for c in rec.get("checkins") or []:
        if not c.get("early"):  # an answer given before the deadline doesn't settle the step
            answers[c.get("which")] = c.get("answer")  # the latest answer for each step
    resolved = _d(case.get("resolved_on"))
    status = rec.get("status")
    steps = [{"key": "asked", "date": _d(rec.get("created_at")), "outcome": "ok", "law": "Sch. II para 2"}]
    added = _d(card_added(rec).get("on"))
    if added:  # v1.6.0 item 7: the card was held when the worker asked; its number came later
        steps.append({"key": "card_added", "date": added, "outcome": "ok", "law": "Sch. II para 1(4)"})
    refused = _d((case.get("refused") or {}).get("on"))
    if refused:  # v1.6.0: the panchayat would not take it or give a dated receipt
        steps.append({"key": "refused", "date": refused, "outcome": "missed", "law": "Sch. II para 2(1), 2(3)"})
    if stamped_on(rec):  # v1.6.0: the office's dated receipt: the 15 days run from here
        steps.append({"key": "stamped", "date": stamped_on(rec), "outcome": "ok", "law": "Sec. 11(1)"})
    due_outcome = "ok" if status == "work_given" else ("missed" if confirmed_no_work(rec, dates["due"]) else None)
    steps.append({"key": "due", "date": dates["due"], "outcome": due_outcome, "law": "Sec. 11(1)", "checkin": "due"})
    if "allowance" in dates:
        missed = any(answers.get(w) == "no" and dates.get(w) and dates[w] >= dates["allowance"]
                     for w in ("enquiry", "resolve"))
        steps.append({"key": "allowance", "date": dates["allowance"], "law": "Sec. 11(5)",
                      "outcome": "ok" if resolved else ("missed" if missed else None)})
    if "grievance" in dates:
        steps.append({"key": "grievance", "date": dates["grievance"], "outcome": "ok", "law": "Sch. II para 11",
                      "reg_no": (case.get("grievance") or {}).get("reg_no")})
        for key, law in (("enquiry", "Sch. I para 28(c)"), ("resolve", "Sch. I para 28(d), (l)")):
            a = answers.get(key)
            if key == "enquiry" and a is None and answers.get("resolve") == "no":
                a = "no"  # still nothing after 15 days, so nothing within the 7 working days either
            outcome = "ok" if (resolved and resolved <= dates[key]) or a == "yes" else ("missed" if a == "no" else None)
            steps.append({"key": key, "date": dates[key], "outcome": outcome, "law": law, "checkin": key})
        esc = case.get("escalation") or {}
        if esc.get("drafted_on"):  # v1.7.0: a draft is not a letter sent: "sent" only once a helper records it
            sent = _d(esc.get("sent_on"))
            steps.append({"key": "escalated", "date": sent or _d(esc.get("drafted_on")), "law": "Sch. I para 28(l), 29",
                          "outcome": "ok" if sent else None, "sent": bool(sent),
                          "drafted_on": esc.get("drafted_on")})
    if "appeal" in dates:
        appeal = case.get("appeal") or {}
        filed = _d(appeal.get("filed_on"))
        steps.append({"key": "order", "date": dates["order"], "outcome": "ok", "law": "Sch. I para 28(i)"})
        # v1.7.0: the filing deadline (45 days from the order) and, once filed, the decision deadline (30 days)
        steps.append({"key": "appeal", "date": dates["appeal"], "law": "Sch. I para 28(j)",
                      "outcome": "ok" if filed and filed <= dates["appeal"] else
                      ("missed" if (filed or today) > dates["appeal"] else None),
                      "drafted": bool(appeal.get("drafted_on")), "filed_on": appeal.get("filed_on")})
        if filed:
            steps.append({"key": "appeal_decision", "date": dates["appeal_decision"], "law": "Sch. I para 28(k)",
                          "outcome": None})
    if "wages" in dates:
        a = answers.get("wages")
        steps.append({"key": "wages", "date": dates["wages_due"], "law": "Sch. II para 6(1)", "checkin": "wages",
                      "outcome": "ok" if a == "yes" else ("missed" if a == "no" else None),
                      "estimated": not (case.get("wages") or {}).get("muster_closed_on")})
    open_seen = False
    for st in steps:
        if st["outcome"] == "ok":
            st["state"] = "done"
        elif st["outcome"] == "missed":
            st["state"] = "late"
        elif not open_seen:
            st["state"] = "next"
            open_seen = True
        else:
            st["state"] = "later"
        st["date"] = st["date"].isoformat() if st["date"] else None
    return steps
