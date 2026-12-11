"""Every clock in the Act: the deadlines after the due date, the check-in calls that follow them, the drafted
letters, and the dashboard's view of them."""
from datetime import date, datetime, timedelta
from pathlib import Path

import pypdfium2 as pdfium
import pytest

from app import config, letters, main, rules, verify_page
from app import prompts as P
from app.dialogue import Call
from test_dialogue import NOW, FakeStore, made_receipt
from test_seal import HI_MONTHS, check, client, make_receipt, what  # noqa: F401 - client is a fixture

S = rules.DEFAULT_SETTINGS


@pytest.fixture
def store():
    return FakeStore()


def at(store, d: date):
    store.now = datetime.combine(d, NOW.timetz())


def checkin(store, which, *answers):
    k = Call(store.services(), kind="checkin", request_id="KKR-0001", which=which)
    r = k.start()
    for a in answers:
        r = k.turn(a)
    return k, r


def due_of(store) -> date:
    return date.fromisoformat(store.reqs["KKR-0001"]["due_date"])


def complaint_filed(store) -> dict:
    """A receipt, no work by the due date, and the caller says yes to the complaint letter."""
    made_receipt(store)
    at(store, due_of(store))
    _, r = checkin(store, "due", "नहीं", "हाँ")
    return r


# ---------------------------------------------------------------- the rules
def test_working_days_skip_sundays_and_listed_holidays():
    # Mon 28 Dec 2026 + 7 working days: Sunday 3 Jan doesn't count
    assert rules.add_working_days(date(2026, 12, 28), 7, "Bihar", S) == date(2027, 1, 5)
    custom = dict(S, holidays={"Bihar": ["2027-01-04", "01-01"]})
    assert rules.add_working_days(date(2026, 12, 28), 7, "Bihar", custom) == date(2027, 1, 7)
    assert rules.add_working_days(date(2026, 12, 24), 1, "Bihar", S) == date(2026, 12, 26)  # 25 Dec is listed
    assert rules.add_working_days(date(2026, 12, 24), 1, "Nowhere", S) == date(2026, 12, 25)


def test_wage_compensation_and_the_estimated_end_of_work():
    assert rules.wage_compensation(3600, 10) == 18.0  # 0.05% a day of the unpaid wages
    assert rules.wage_compensation(3600, -3) == 0
    assert rules.work_end_estimate(date(2026, 12, 14), 12) == date(2026, 12, 26)  # Sundays off


def test_every_date_follows_the_act():
    rec = {"due_date": "2026-12-28", "status": "overdue", "state": "Bihar", "created_at": "2026-12-13T11:00:00+05:30",
           "case": {"grievance": {"filed_on": "2026-12-28"}, "order": {"on": "2027-01-20"}}}
    d = rules.case_dates(rec, S)
    assert d["before"] == date(2026, 12, 23)
    assert d["allowance"] == date(2027, 1, 12)   # Sec. 11(5): within 15 days of becoming due
    assert d["enquiry"] == date(2027, 1, 5)      # Sch. I para 28(c): 7 working days
    assert d["resolve"] == date(2027, 1, 12)     # para 28(d), (l): 15 days
    assert d["appeal"] == date(2027, 3, 6)       # para 28(j): 45 days from the order
    work = dict(rec, status="work_given", start_date="2026-12-14", days_worked=12, case={})
    w = rules.case_dates(work, S)
    assert w["muster_closed"] == date(2026, 12, 26) and w["wages_due"] == date(2027, 1, 10)
    assert w["wages"] == date(2027, 1, 12)       # Sch. II para 6(1): compensation from the 17th day
    entered = dict(work, case={"wages": {"muster_closed_on": "2026-12-31"}})
    assert rules.case_dates(entered, S)["wages_due"] == date(2027, 1, 15)


def test_the_timeline_marks_each_step():
    rec = {"due_date": "2026-12-28", "status": "overdue", "state": "Bihar", "created_at": "2026-12-13T11:00:00+05:30",
           "checkins": [{"which": "due", "answer": "no", "t": "2026-12-28T10:00:00+05:30"},
                        {"which": "enquiry", "answer": "no", "early": True}],
           "case": {"grievance": {"filed_on": "2026-12-28", "reg_no": None}}}
    steps = rules.case_steps(rec, S, date(2027, 1, 3))
    assert [s["key"] for s in steps] == ["asked", "due", "allowance", "grievance", "enquiry", "resolve"]
    # an answer given before a deadline doesn't settle that step
    assert {s["key"]: s["state"] for s in steps} == {"asked": "done", "due": "late", "allowance": "next",
                                                    "grievance": "done", "enquiry": "later", "resolve": "later"}
    assert all(s["law"] for s in steps) and steps[4]["date"] == "2027-01-05"
    rec["checkins"] += [{"which": "enquiry", "answer": "no"}, {"which": "resolve", "answer": "no"}]
    rec["case"]["escalation"] = {"drafted_on": "2027-01-12"}
    states = {s["key"]: s["state"] for s in rules.case_steps(rec, S, date(2027, 1, 12))}
    assert states["allowance"] == "late" and states["enquiry"] == "late" and states["resolve"] == "late"
    # v1.7.0: a drafted letter is not a letter sent: open ("Draft prepared") until a helper records the dispatch
    esc = next(s for s in rules.case_steps(rec, S, date(2027, 1, 12)) if s["key"] == "escalated")
    assert esc["state"] == "next" and esc["sent"] is False and esc["date"] == "2027-01-12"
    rec["case"]["escalation"]["sent_on"] = "2027-01-14"
    esc = next(s for s in rules.case_steps(rec, S, date(2027, 1, 14)) if s["key"] == "escalated")
    assert esc["state"] == "done" and esc["sent"] is True and esc["date"] == "2027-01-14"
    assert rules.case_steps(dict(rec, incomplete_reason="names"), S, date(2027, 1, 12)) == []


# ---------------------------------------------------------------- the calls
def test_no_work_before_the_due_date_is_only_noted(store):
    made_receipt(store)
    _, r = checkin(store, "due", "नहीं")
    assert r["ended"] and not r.get("allowance") and store.reqs["KKR-0001"]["status"] == "waiting"


def test_on_the_due_date_the_complaint_is_opt_in_and_drafted_for_the_union(store):
    made_receipt(store)
    at(store, due_of(store))
    k, r = checkin(store, "due", "नहीं")
    # 1.4.0: the "no work" answer is saved (red), and ONE question follows. Nothing is drafted before a yes.
    assert r["state"] == "GRIEVANCE_OFFER" and not r["ended"] and not r.get("allowance") and not r.get("letter")
    assert store.reqs["KKR-0001"]["status"] == "overdue" and not store.reqs["KKR-0001"].get("allowance_pdf")
    assert not store.letters and not store.events
    assert r["agent"][-1]["en"].startswith("Shall we prepare an allowance application and a complaint letter")
    r = k.turn("हाँ")
    rec = store.reqs["KKR-0001"]
    g = rec["case"]["grievance"]
    assert r["ended"] and r["letter"] == {"grievance": "KKR-0001-grievance.pdf"} and store.events == ["grievance"]
    assert r["allowance"] == {"allowance_pdf": "KKR-0001-allowance.pdf"} and rec["allowance_pdf"]
    assert g == {"drafted_on": rec["due_date"], "filed_on": rec["due_date"], "via": "union", "reg_no": None}
    assert rec["shared_with_union"] and rec["letters"]["grievance"]
    enquiry = rules.add_working_days(due_of(store), 7, rec["state"], S)
    said = [m["en"] for m in r["agent"]]
    assert said[0] == "The allowance application is ready."
    assert "seven working days" in said[1] and f"{enquiry.day} {P.EN_MONTHS[enquiry.month - 1]}" in said[1]


@pytest.mark.parametrize("answer", ["नहीं", "रहने दो", "cancel", "नहीं चाहिए", "मत बनाओ"])
def test_no_or_cancel_at_the_offer_drafts_nothing(store, answer):
    """S's bug report: pressing cancel at the due-date check-in still made the "no work" allowance PDF."""
    made_receipt(store)
    at(store, due_of(store))
    k, r = checkin(store, "due", "नहीं")
    assert r["state"] == "GRIEVANCE_OFFER"
    r = k.turn(answer)
    rec = store.reqs["KKR-0001"]
    assert r["ended"] and not r.get("allowance") and not r.get("letter"), answer
    assert not rec.get("allowance_pdf") and not rec.get("case") and not rec.get("shared_with_union")
    assert not store.letters and not store.events
    assert rec["status"] == "overdue" and rec["checkins"][-1]["answer"] == "no"  # the answer itself is kept
    assert r["agent"][0]["en"].startswith("Okay, nothing has been prepared or sent.")


def test_a_hang_up_at_the_offer_drafts_nothing(store):
    made_receipt(store)
    at(store, due_of(store))
    k, r = checkin(store, "due", "नहीं")
    r = k.hangup()  # the red button on screen, or the worker putting the phone down
    rec = store.reqs["KKR-0001"]
    assert r["ended"] and not r.get("allowance") and not rec.get("allowance_pdf") and not store.letters
    assert rec["status"] == "overdue" and not rec.get("case")


def test_two_unclear_answers_at_the_offer_draft_nothing(store):
    made_receipt(store)
    at(store, due_of(store))
    k, r = checkin(store, "due", "नहीं")
    r = k.turn("हम्म")
    assert r["state"] == "GRIEVANCE_OFFER" and not r["ended"]
    r = k.turn("बाद में")
    assert r["ended"] and not r.get("allowance") and not store.letters
    assert not store.reqs["KKR-0001"].get("allowance_pdf")


def test_silence_at_the_complaint_offer_sends_nothing(store):
    made_receipt(store)
    at(store, due_of(store))
    k, r = checkin(store, "due", "नहीं")
    assert r["state"] == "GRIEVANCE_OFFER"
    r = k.turn(None, event="no_speech")
    assert r["repeated"] and r["state"] == "GRIEVANCE_OFFER"
    r = k.turn(None, event="no_speech")
    assert r["ended"] and not store.letters and not store.reqs["KKR-0001"].get("case")
    assert not r.get("allowance") and not store.reqs["KKR-0001"].get("allowance_pdf")
    assert "nothing has been prepared or sent" in r["agent"][0]["en"]


def test_a_complaint_already_under_way_is_not_offered_again(store):
    complaint_filed(store)
    k, r = checkin(store, "due", "नहीं")
    # only the allowance is offered now, and still only on a yes
    assert r["state"] == "GRIEVANCE_OFFER" and not r.get("allowance")
    assert r["agent"][-1]["en"] == "Shall we prepare the allowance application for you?"
    r = k.turn("हाँ")
    assert r["ended"] and r["allowance"] and store.letters == ["grievance"] and not r.get("letter")
    assert [m["en"] for m in r["agent"]][0] == "The allowance application is ready."


def test_enquiry_and_resolve_calls_follow_the_deadlines(store):
    complaint_filed(store)
    rec = store.reqs["KKR-0001"]
    d = rules.case_dates(rec, S)
    k, r = checkin(store, "enquiry")
    assert "kaam ya berozgari bhatta mila" in r["agent"][0]["roman"]
    # before the deadline: the law still gives time, nothing is drafted
    at(store, d["enquiry"] - timedelta(days=1))
    _, r = checkin(store, "enquiry", "नहीं")
    assert r["ended"] and rec["checkins"][-1]["early"] and store.letters == ["grievance"]
    assert f"{d['enquiry'].day} {P.EN_MONTHS[d['enquiry'].month - 1]}" in r["agent"][0]["en"]
    # on the deadline: noted as missed, with the date it goes up by itself
    at(store, d["enquiry"])
    _, r = checkin(store, "enquiry", "नहीं")
    assert "seven working days" in r["agent"][0]["en"] and store.letters == ["grievance"]
    # 15 days and still nothing: a drafted letter to the district level
    at(store, d["resolve"])
    _, r = checkin(store, "resolve", "नहीं")
    assert r["letter"] == {"escalation": "KKR-0001-escalation.pdf"} and rec["case"]["escalation"]["to"] == "district"
    assert "Ombudsperson" in r["agent"][0]["en"]
    states = {s["key"]: s["state"] for s in rules.case_steps(rec, S, d["resolve"])}
    assert states["enquiry"] == "late" and states["resolve"] == "late" and states["escalated"] == "next"


def test_a_yes_closes_the_complaint(store):
    complaint_filed(store)
    rec = store.reqs["KKR-0001"]
    at(store, rules.case_dates(rec, S)["enquiry"])
    _, r = checkin(store, "enquiry", "हाँ")
    assert r["ended"] and rec["case"]["resolved_on"] and store.events[-1] == "resolved"
    states = {s["key"]: s["state"] for s in rules.case_steps(rec, S, store.now.date())}
    assert states["enquiry"] == "done" and states["allowance"] == "done"


def test_the_wage_clock(store):
    made_receipt(store)
    _, r = checkin(store, "due", "हाँ", "बारह दिन")
    rec = store.reqs["KKR-0001"]
    assert rec["status"] == "work_given" and rec["days_worked"] == 12
    d = rules.case_dates(rec, S)
    _, r = checkin(store, "wages")
    assert "mazdoori ka paisa mil gaya" in r["agent"][0]["roman"]
    at(store, d["wages_due"])  # still within the 15 days
    _, r = checkin(store, "wages", "नहीं")
    assert rec["checkins"][-1]["early"] and not store.letters
    at(store, d["wages"])
    _, r = checkin(store, "wages", "नहीं")
    assert r["letter"] == {"wages": "KKR-0001-wages.pdf"} and "0.05 percent" in r["agent"][0]["en"]
    _, r = checkin(store, "wages", "हाँ")
    assert rec["case"]["wages_paid_on"] and store.events[-1] == "wages_paid"


@pytest.mark.parametrize("words", ["अब कॉल मत करो", "ab call mat karo", "mujhe phone nahi chahiye", "फोन बंद करो"])
def test_stop_calls_on_any_check_in(store, words):
    made_receipt(store)
    _, r = checkin(store, "before", words)
    assert r["ended"] and r["calls_stopped"] and store.reqs["KKR-0001"]["case"]["calls_stopped_on"]
    assert "won't call you again" in r["agent"][0]["en"]


def test_stop_words_never_trigger_on_ordinary_answers(store):
    made_receipt(store)
    _, r = checkin(store, "before", "नहीं, अभी काम नहीं मिला")
    assert r["ended"] and not r.get("calls_stopped") and not store.reqs["KKR-0001"].get("case")


def test_demo_checkins_are_marked(store):
    made_receipt(store)
    store.demo_date = due_of(store)
    at(store, store.demo_date)
    checkin(store, "due", "नहीं", "नहीं")
    assert store.reqs["KKR-0001"]["checkins"][-1]["demo_date"] is True


def test_the_new_lines_inform_and_never_promise_money_or_scare():
    keys = ["checkin_no_due", "checkin_intro_grievance", "checkin_intro_wages", "drafts_offer", "allowance_offer",
            "allowance_drafted", "help_line", "grievance_drafted", "grievance_declined", "case_resolved",
            "enquiry_no", "resolve_no", "still_time", "wages_no", "calls_stopped"]
    for k in keys:
        assert set(P.T[k]) >= {"hi", "roman", "en", "od", "te", "kn"}, k
        en = P.T[k]["en"].lower()
        for bad in ("you will get", "will be paid", "guarantee", "you will lose", "last chance", "hurry", "penalty",
                    "or else", "must act"):
            assert bad not in en, (k, bad)


# ---------------------------------------------------------------- the letters
@pytest.mark.parametrize("lang", ["hi", "od", "te", "kn"])
def test_letters_render_as_drafts_in_every_language(tmp_path, lang):
    rec = {"id": "KKR-0099", "created_at": "2026-12-13T11:05:00+05:30", "phone": "+91 98765 43210", "lang": lang,
           "status": "overdue", "names": [{"name": "Sunita Devi", "rel": None}], "job_card": "BH-05-002-014-001/245",
           "village": "Rampur", "state": "Bihar", "start_date": "2026-12-14", "days": 14, "due_date": "2026-12-28",
           "checkins": [{"t": "2026-12-28T10:00:00+05:30", "which": "due", "answer": "no"}],
           "case": {"grievance": {"filed_on": "2026-12-28", "reg_no": "BR/26/1"}, "order": {"on": "2027-01-20"}}}
    verify = {"url": "https://example.org/v/KKR-0099?h=00&n=1", "base": "https://example.org",
              "code": "0123 4567 89AB CDEF", "line": 1}
    for kind in letters.KINDS:
        r = dict(rec, status="work_given", days_worked=12, case={}) if kind == "wages" else rec
        path = letters.make_letter(kind, r, tmp_path, S, verify=verify, today=date(2027, 1, 12),
                                   demo_date=date(2027, 1, 12))[kind]
        pdf = pdfium.PdfDocument(path)
        text = "".join(pdf[i].get_textpage().get_text_range() for i in range(len(pdf)))
        assert 1 <= len(pdf) <= 2, (kind, len(pdf))
        assert "DRAFT" in text and "KKR-0099" in text and "0123 4567 89AB CDEF" in text, kind
        pdf.close()
    with pytest.raises(ValueError):
        letters.make_letter("bogus", rec, tmp_path, S)


def test_wage_letter_uses_supplied_amount_and_dates():
    rec = {"id": "KKR-0098", "status": "work_given", "state": "Bihar", "start_date": "2026-12-14", "days_worked": 12,
           "due_date": "2026-12-28", "created_at": "2026-12-13T11:05:00+05:30"}
    f = letters.facts("wages", rec, dict(S, wage_rates={"Bihar": 310}), date(2027, 1, 21))
    assert f["unpaid"] is None and f["closed"] is None and f["comp"] is None
    rec["case"] = {"wages": {"muster_closed_on": "2026-12-26", "reported_unpaid_on": "2027-01-21",
                            "unpaid_amount": 3720}}
    f = letters.facts("wages", rec, S, date(2027, 1, 22))
    assert f["unpaid"] == 3720 and f["closed"] == date(2026, 12, 26)
    assert f["late"] == 10 and f["comp"] == 18.6  # 21 Jan is 10 days past the 16th day (11 Jan)


# ---------------------------------------------------------------- over HTTP
def turn(c, cid, text):
    return c.post(f"/api/calls/{cid}/turn", json={"transcript": text}).json()


def start(c, rid, which, jump=False):
    return c.post("/api/calls", json={"kind": "checkin", "request_id": rid, "which": which, "jump": jump})


def pdf_text(response):
    assert response.status_code == 200
    with pdfium.PdfDocument(response.content) as pdf:
        return " ".join(" ".join(page.get_textpage().get_text_range().split()) for page in pdf)


def test_the_whole_complaint_over_http(client):
    r = make_receipt(client, caller="+91 90000 31001")
    rid = r["id"]
    assert set(r["checkins_open"]) == {"before", "due"} and [s["key"] for s in r["steps"]] == ["asked", "due"]
    assert start(client, rid, "enquiry").status_code == 400   # no complaint yet
    assert start(client, rid, "wages").status_code == 400     # no work yet
    assert start(client, rid, "someday").status_code == 400

    # demo: the due-date call acts as if today were the due date
    cid = start(client, rid, "due", jump=True).json()["call_id"]
    assert turn(client, cid, "नहीं")["state"] == "GRIEVANCE_OFFER"
    v = turn(client, cid, "हाँ")
    assert v["ended"] and client.get(v["letter"]["grievance"]).content[:4] == b"%PDF"
    allowance = pdf_text(client.get(v["allowance"]["url"]))
    assert "बेरोज़गारी" in allowance and "बकाया मज़दूरी" not in allowance
    rec = v["request"]
    assert rec["checkins"][-1]["demo_date"] is True and rec["case"]["grievance"]["filed_on"] == rec["due_date"]
    assert set(rec["checkins_open"]) == {"due", "enquiry", "resolve"}
    assert rec["urls"]["letters"]["grievance"].endswith("/files/letter-grievance.pdf")
    # the complaint is a line in the record book, and the receipt still checks green
    res = check(client, rec)
    assert res["result"] == "ok" and what(res).get("case") is True

    # demo: jump to the 15-day deadline -> letter to the district level
    cid = start(client, rid, "resolve", jump=True).json()["call_id"]
    v = turn(client, cid, "नहीं")
    assert v["ended"] and client.get(v["letter"]["escalation"]).status_code == 200
    steps = {s["key"]: s["state"] for s in v["request"]["steps"]}
    assert steps["resolve"] == "late" and steps["escalated"] == "next"  # v1.7.0: drafted, not yet sent
    assert steps["enquiry"] == "late"  # no enquiry call was made, but nothing came in 15 days either

    # the union files it: the helper enters the registration number and the date of an order
    assert client.post(f"/api/requests/{rid}/letters/appeal").status_code == 400  # needs the order date
    filed = date.fromisoformat(rec["case"]["grievance"]["filed_on"])
    u = client.put(f"/api/requests/{rid}/case", json={"grievance_reg_no": "BR/2026/77",
                                                      "order_on": (filed + timedelta(days=20)).isoformat()})
    assert u.status_code == 200 and u.json()["case"]["grievance"]["reg_no"] == "BR/2026/77"
    a = client.post(f"/api/requests/{rid}/letters/appeal")
    assert a.status_code == 200 and client.get(a.json()["urls"]["letters"]["appeal"]).content[:4] == b"%PDF"
    keys = [s["key"] for s in a.json()["steps"]]
    # v1.7.0: drafted is not filed: the filing deadline stays open until the helper enters the filing date
    assert keys[-2:] == ["order", "appeal"] and a.json()["steps"][-1]["state"] != "done"
    assert a.json()["steps"][-1]["drafted"] is True
    f = client.put(f"/api/requests/{rid}/case", json={"appeal_filed_on": (filed + timedelta(days=22)).isoformat()})
    assert f.status_code == 200, f.text
    steps = f.json()["steps"]
    assert [s["key"] for s in steps][-3:] == ["order", "appeal", "appeal_decision"]
    assert steps[-2]["state"] == "done" and steps[-1]["date"] == (filed + timedelta(days=52)).isoformat()
    assert client.post(f"/api/requests/{rid}/letters/bogus").status_code == 404
    assert check(client, rec)["result"] == "ok"

    # a quiet edit of the complaint dates in the database is caught
    case = main.store.get_request(rid)["case"]
    main.store.update_request(rid, {"case": dict(case, grievance=dict(case["grievance"], filed_on="2026-12-01"))})
    res = check(client, rec)
    assert res["result"] == "changed" and what(res)["case"] is False
    main.store.update_request(rid, {"case": case})
    assert check(client, rec)["result"] == "ok"


def test_wages_over_http(client):
    r = make_receipt(client, caller="+91 90000 31002")
    rid = r["id"]
    original = client.get(r["urls"]["application_pdf"])
    original_text = pdf_text(original)
    assert "काम की माँग" in original_text and "बकाया मज़दूरी" not in original_text
    cid = start(client, rid, "due").json()["call_id"]
    turn(client, cid, "काम मिला लेकिन मज़दूरी नहीं मिली")
    v = turn(client, cid, "बारह दिन")
    assert v["request"]["status"] == "work_given" and set(v["request"]["checkins_open"]) == {"wages"}
    wage_url = v["letter"]["wages"]
    first_draft = Path(main.store.get_request(rid)["letters"]["wages"])
    first_bytes = first_draft.read_bytes()
    assert v["request"]["urls"]["letters"]["wages"] == wage_url
    wage_text = pdf_text(client.get(wage_url))
    assert "बकाया मज़दूरी" in wage_text and "बेरोज़गारी भत्ता" not in wage_text and rid in wage_text
    assert not v["request"]["urls"]["allowance_pdf"]
    assert client.get(r["urls"]["application_pdf"]).content == original.content
    assert start(client, rid, "due").status_code == 400  # work was already given
    cid = start(client, rid, "wages", jump=True).json()["call_id"]
    v = turn(client, cid, "नहीं")
    assert client.get(v["letter"]["wages"]).content[:4] == b"%PDF"
    closed = date.fromisoformat(v["request"]["start_date"]) + timedelta(days=20)
    u = client.put(f"/api/requests/{rid}/case", json={"muster_closed_on": closed.isoformat(), "unpaid_wages": 3720})
    step = next(s for s in u.json()["steps"] if s["key"] == "wages")
    assert step["date"] == (closed + timedelta(days=15)).isoformat() and not step["estimated"]
    assert u.json()["case"]["wages"]["unpaid_amount"] == 3720
    newer = Path(main.store.get_request(rid)["letters"]["wages"])
    assert newer != first_draft and first_draft.read_bytes() == first_bytes


def test_stop_calls_over_http(client):
    r = make_receipt(client, caller="+91 90000 31003")
    rid = r["id"]
    cid = start(client, rid, "before").json()["call_id"]
    v = turn(client, cid, "अब कॉल मत करो")
    assert v["ended"] and v["calls_stopped"] and v["request"]["calls_stopped"]
    assert start(client, rid, "before").status_code == 409
    u = client.put(f"/api/requests/{rid}/case", json={"calls_stopped": False})
    assert u.status_code == 200 and not u.json()["calls_stopped"]
    assert start(client, rid, "before").status_code == 200


def test_demo_jump_needs_demo_tools(client, monkeypatch):
    r = make_receipt(client, caller="+91 90000 31004")
    monkeypatch.setattr(config, "DEMO_TOOLS", False)
    assert start(client, r["id"], "due", jump=True).status_code == 403
    assert start(client, r["id"], "due").status_code == 200


def test_case_dates_are_checked(client):
    r = make_receipt(client, caller="+91 90000 31005")
    rid = r["id"]
    put = lambda **kw: client.put(f"/api/requests/{rid}/case", json=kw)  # noqa: E731
    assert put(grievance_reg_no="X1").status_code == 400            # no complaint date yet
    assert put(order_on="2027-01-20").status_code == 400            # an order needs a complaint
    assert put(muster_closed_on="2027-01-20").status_code == 400    # no work given
    assert put(grievance_filed_on="20-01-2027").status_code == 400  # not a date
    made = date.fromisoformat(r["created_at"][:10])
    assert put(grievance_filed_on=(made - timedelta(days=1)).isoformat()).status_code == 400
    assert put(grievance_filed_on=(made + timedelta(days=500)).isoformat()).status_code == 400
    assert put().status_code == 400                                 # nothing to change
    ok = put(grievance_filed_on=(made + timedelta(days=16)).isoformat(), grievance_reg_no="BR/1")
    assert ok.status_code == 200 and ok.json()["case"]["grievance"]["via"] == "helper"
    assert "enquiry" in ok.json()["checkins_open"]
    assert client.put("/api/requests/KKR-9999/case", json={"calls_stopped": False}).status_code == 404


def test_wage_rate_and_holiday_settings_are_checked(client):
    put = lambda body: client.put("/api/settings", json=body)  # noqa: E731
    for bad in ({"wage_rates": {"Bihar": -5}}, {"wage_rates": {"Bihar": "300"}}, {"wage_rates": {"Goa": 300}},
                {"wage_rates": {"Bihar": True}}, {"wage_rates": [300]}, {"holidays": {"Bihar": ["13-45"]}},
                {"holidays": {"Bihar": "01-26"}}, {"holidays": {"Goa": ["01-26"]}},
                {"holidays": {"Bihar": ["2027-02-30"]}}):
        assert put(bad).status_code == 400, bad
    s = put({"wage_rates": {"Bihar": 310, "Jharkhand": 300, "Odisha": 300.5},
             "holidays": {"Bihar": ["2027-01-04", "1-26", "01-26"], "Jharkhand": [], "Odisha": ["12-25"]}}).json()
    assert s["wage_rates"]["Bihar"] == 310 and s["wage_rates"]["Odisha"] == 300.5
    assert s["holidays"]["Bihar"] == ["01-26", "2027-01-04"]
    client.post("/api/settings/reset")


def test_the_check_page_names_the_complaint_check():
    html = verify_page.render({"result": "ok", "receipt": "KKR-0001", "code": "ab" * 32, "line": 1, "line_asked": 1,
                               "sealed_at": "2026-12-13T11:05:00+05:30", "facts": None,
                               "checks": [{"what": "case", "ok": True}], "deleted": None})
    assert "Complaint dates and steps" in html
