"""v1.7.0: the findings from Sandeep's test run (11 Dec 2026), each reproduced with fresh fictional workers.

1. A stamp date saves on a fresh receipt; the tamper demo explains the 400, the red QR and the "1 February".
2. An unpaid-wages complaint belongs to the receipt the call was about; the dashboard lists by receipt number.
3. The confirmed days and the full job card reach every PDF; an LLM can't turn 14 days into 15.
4. Wage compensation counts the days beyond the 16th; spoken deadlines say which deadline they are.
5. District letter: draft until sent; an appeal is never dated before its order; "समाधान", not "हल" (plough);
   the registration number appears once entered.
"""
import hashlib
import re
from datetime import date, timedelta

import pypdfium2 as pdfium
import pytest

from app import config, letters, main, rules
from app.dialogue import SAMPLES, Call
from test_dialogue import FakeStore
from test_seal import check, client, what  # noqa: F401 - client is a fixture

S = rules.DEFAULT_SETTINGS
DAY = "2026-12-13"  # the call's date in these tests: start 15 Jan 2027 -> work due by 30 Jan 2027
KAMLA = ("मैं कमला देवी हूँ, मेरा जॉब कार्ड नंबर BH 07 003 021 004 बटा 112 है। मुझे पंद्रह जनवरी से चौदह दिन काम "
         "चाहिए।")
GEETA = ("मैं गीता कुमारी हूँ, मेरा जॉब कार्ड नंबर JH 04 006 019 003 बटा 57 है। मुझे पंद्रह जनवरी से चौदह दिन काम "
         "चाहिए।")
SURESH = ("मैं सुरेश पासवान हूँ, मेरा जॉब कार्ड नंबर BH 02 001 015 002 बटा 38 है। मुझे पंद्रह जनवरी से बारह दिन काम "
          "चाहिए।")


@pytest.fixture
def demo_day(monkeypatch):
    monkeypatch.setattr(config, "DEMO_TODAY", DAY)


def turn(c, cid, text):
    r = c.post(f"/api/calls/{cid}/turn", json={"transcript": text})
    assert r.status_code == 200, r.text
    return r.json()


def request_call(c, words, village, caller, lang="hi", yes="हाँ", no="नहीं"):
    """A whole request call: consent, the request, any field asked, read-back, (farm pause), share: no."""
    r = c.post("/api/calls", json={"lang": lang, "caller_id": caller}).json()
    cid = r["call_id"]
    turn(c, cid, yes)
    r = turn(c, cid, words)
    readback = None
    for _ in range(4):
        if r["state"] == "ASK" and r["focus"] == "village":
            r = turn(c, cid, village)
        elif r["state"] == "READBACK":
            readback = r["agent"][-1]
            r = turn(c, cid, yes)
        elif r["state"] == "PAUSE_OFFER":
            r = turn(c, cid, yes)
        else:
            break
    assert r["state"] == "SHARE", (r["state"], [m.get("en") for m in r["agent"]])
    rid = r["receipt"]["id"]
    r = turn(c, cid, no)
    assert r["ended"]
    return c.get(f"/api/requests/{rid}").json(), readback


def checkin(c, rid, which, *answers, jump=True):
    r = c.post("/api/calls", json={"kind": "checkin", "request_id": rid, "which": which, "jump": jump})
    assert r.status_code == 200, r.text
    r = r.json()
    for a in answers:
        r = turn(c, r["call_id"], a)
    return r


def pdf(c, url) -> tuple[bytes, str]:
    resp = c.get(url)
    assert resp.status_code == 200, url
    with pdfium.PdfDocument(resp.content) as doc:
        text = " ".join(" ".join(doc[i].get_textpage().get_text_range().split()) for i in range(len(doc)))
    return resp.content, text


def book_lines(c, rid) -> list:
    return [x for x in c.get("/api/book").json()["lines"] if x.get("receipt_id") == rid]


# ---------------------------------------------------------------- 1. the stamp date
def test_a_stamp_date_saves_and_the_sealed_original_stays_intact(client, demo_day):
    r, _ = request_call(client, KAMLA, "सोनबरसा", "+91 90000 70101")
    rid = r["id"]
    assert (r["start_date"], r["days"], r["job_card"]) == ("2027-01-15", 14, "BH-07-003-021-004/112")
    assert r["due_date"] == "2027-01-30" and r["due_provisional"] is True
    before, text = pdf(client, r["urls"]["application_pdf"])
    assert "BH-07-003-021-004/112" in text and "30" in text and "2027" in text
    lines = len(book_lines(client, rid))
    assert check(client, r)["result"] == "ok"

    u = client.put(f"/api/requests/{rid}/case", json={"stamped_on": "2026-12-24"})
    assert u.status_code == 200, u.text
    v = u.json()
    assert v["application_received_on"] == "2026-12-24" and v["due_date"] == "2027-01-30"
    assert v["due_provisional"] is False and v["case"]["allocation_deadline"]["date"] == "2027-01-30"
    assert v["start_date"] == "2027-01-15"
    assert [s["key"] for s in v["steps"]][:3] == ["asked", "stamped", "due"]
    # the original PDF is the same file, the QR check stays green, and the stamp is one more line in the book
    after, _ = pdf(client, v["urls"]["application_pdf"])
    assert hashlib.sha256(after).digest() == hashlib.sha256(before).digest()
    res = check(client, v)
    assert res["result"] == "ok" and what(res) == {"details": True, "case": True, "book": True}
    assert len(book_lines(client, rid)) == lines + 1 and client.get("/api/book").json()["check"]["ok"]

    # taken out again: the deadline is provisional again, and no "statutory" deadline is left behind
    v = client.put(f"/api/requests/{rid}/case", json={"stamped_on": None}).json()
    assert v["due_provisional"] is True and "allocation_deadline" not in v["case"]
    assert v["application_received_on"] is None


def test_the_tamper_demo_explains_the_400_and_the_1_february(client, demo_day, monkeypatch):
    # a receipt made on 23 Dec: the tamper demo moves its date to 25 Dec, after a stamp dated 24 Dec
    monkeypatch.setattr(config, "DEMO_TODAY", "2026-12-23")
    r, _ = request_call(client, KAMLA, "सोनबरसा", "+91 90000 70102")
    rid = r["id"]
    t = client.post(f"/api/requests/{rid}/tamper").json()
    assert t["demo_tampered"] is True and t["seal"]["details_ok"] is False
    assert t["due_date_from_call"] == "2027-02-01" and t["due_date_sealed"] == "2027-01-30"
    assert t["created_at_sealed"].startswith("2026-12-23") and t["created_at"].startswith("2026-12-25")
    assert check(client, t)["result"] == "changed"
    # nothing new is saved, drafted or called about while it is tampered, and the reason says what to do
    for resp in (client.put(f"/api/requests/{rid}/case", json={"stamped_on": "2026-12-24"}),
                 client.put(f"/api/requests/{rid}/case", json={"refused_on": "2026-12-26"}),
                 client.post("/api/calls", json={"kind": "checkin", "request_id": rid, "which": "due", "jump": True})):
        assert resp.status_code == 409 and "Undo the change" in resp.json()["detail"]
    # undone: the same stamp date saves, and everything checks green again
    u = client.post(f"/api/requests/{rid}/tamper").json()
    assert u["demo_tampered"] is False and u["seal"]["details_ok"] is True
    v = client.put(f"/api/requests/{rid}/case", json={"stamped_on": "2026-12-24"})
    assert v.status_code == 200 and v.json()["due_date"] == "2027-01-30"
    assert check(client, v.json())["result"] == "ok"


def test_a_stamp_before_the_receipt_is_refused_in_words(client, demo_day):
    r, _ = request_call(client, KAMLA, "सोनबरसा", "+91 90000 70103")
    resp = client.put(f"/api/requests/{r['id']}/case", json={"stamped_on": "2026-12-12"})
    assert resp.status_code == 400
    msg = resp.json()["detail"]
    assert "12 December 2026" in msg and "13 December 2026" in msg and "before this receipt was made" in msg


# ---------------------------------------------------------------- 2. the right case
def test_unpaid_wages_go_on_the_receipt_the_call_was_about(client, demo_day):
    a, _ = request_call(client, SURESH, "सोनबरसा", "+91 90000 70201")
    b, _ = request_call(client, GEETA, "चंदनपुर", "+91 90000 70202")
    assert a["job_card"] != b["job_card"] and a["names"][0]["name"] != b["names"][0]["name"]
    r = checkin(client, b["id"], "due", "काम मिला लेकिन मज़दूरी नहीं मिली", "दस दिन")
    assert r["ended"] and r["request"]["id"] == b["id"] and set(r["letter"]) == {"wages"}
    assert "separate from the deadline to give work" in " ".join(m["en"] for m in r["agent"])
    b2, a2 = client.get(f"/api/requests/{b['id']}").json(), client.get(f"/api/requests/{a['id']}").json()
    assert b2["status"] == "work_given" and b2["days_worked"] == 10 and a2["status"] == "waiting"
    assert not a2["urls"]["letters"]
    _, text = pdf(client, b2["urls"]["letters"]["wages"])
    assert b["id"] in text and "JH-04-006-019-003/57" in text
    assert a["id"] not in text and "BH-02-001-015-002/38" not in text
    assert text.count("____") >= 4  # amount, closing date, wage deadline, compensation: blanks, nothing invented
    assert pdf(client, b2["urls"]["application_pdf"])[1]  # the work-demand PDF is still there, apart
    # the eligible no-work path on the other receipt drafts the unemployment allowance application
    r = checkin(client, a["id"], "due", "नहीं, काम नहीं मिला", "हाँ")
    a3 = client.get(f"/api/requests/{a['id']}").json()
    assert a3["status"] == "overdue" and a3["urls"]["allowance_pdf"]
    _, text = pdf(client, a3["urls"]["allowance_pdf"])
    assert a["id"] in text and "BH-02-001-015-002/38" in text and b["id"] not in text


def test_the_dashboard_and_a_returning_caller_go_by_receipt_number(client, demo_day):
    a, _ = request_call(client, SURESH, "सोनबरसा", "+91 90000 70203")
    b, _ = request_call(client, GEETA, "चंदनपुर", "+91 90000 70203")
    client.post(f"/api/requests/{a['id']}/tamper")  # the older receipt now looks two days newer
    ids = [x["id"] for x in client.get("/api/requests").json()["requests"]]
    real = [i for i in ids if not i.startswith("KKR-9")]
    assert real.index(b["id"]) < real.index(a["id"])  # newest receipt number first, whatever the dates say
    samples = [i for i in ids if i.startswith("KKR-9")]
    assert ids == real + samples  # samples last
    assert main._returning_receipt("+91 90000 70203", "web", {"greet_returning": "all"}) == b["id"]
    client.post(f"/api/requests/{a['id']}/tamper")


# ---------------------------------------------------------------- 3. days and job card into every PDF
@pytest.mark.parametrize("lang,words,card,start,days", [
    ("hi", "मेरा जॉब कार्ड नंबर BH 07 003 021 004 बटा 112, 15 जनवरी से 14 दिन काम चाहिए", "BH-07-003-021-004/112",
     date(2027, 1, 15), 14),
    ("hi", "मेरा जॉब कार्ड नंबर BH 07 003 021 004 बटा 112 14 दिन 15 जनवरी से", "BH-07-003-021-004/112",
     date(2027, 1, 15), 14),
    ("hi", "मेरा जॉब कार्ड नंबर बी एच, शून्य सात, शून्य शून्य तीन, शून्य दो एक, शून्य शून्य चार, बटा एक सौ बारह, पंद्रह "
           "जनवरी से चौदह दिन", "BH-07-003-021-004/112", date(2027, 1, 15), 14),
    ("hi", "Main Kamla, job card BH 07 003 021 004 slash 112 pandrah january se chaudah din kaam chahiye",
     "BH-07-003-021-004/112", date(2027, 1, 15), 14),
    ("hi", "जॉब कार्ड BH 07 003 021 004 बटा 12 जनवरी 15 से", "BH-07-003-021-004/12", date(2027, 1, 15), None),
    ("te", "జాబ్ కార్డు నంబర్ AP 03 021 007 015 స్లాష్ 28, 15 జనవరి నుండి 14 రోజులు", "AP-03-021-007-015/28",
     date(2027, 1, 15), 14),
    ("te", "జాబ్ కార్డు నంబర్ AP 03 021 007 015 స్లాష్ 428, జనవరి పదిహేను నుండి 14 రోజులు", "AP-03-021-007-015/428",
     date(2027, 1, 15), 14),
    ("od", "ଜବ୍ କାର୍ଡ ନମ୍ବର OR 12 004 019 003 ସ୍ଲାସ 56, 15 ଜାନୁଆରୀରୁ 14 ଦିନ", "OR-12-004-019-003/56",
     date(2027, 1, 15), 14),
    ("kn", "ಜಾಬ್ ಕಾರ್ಡ್ ಸಂಖ್ಯೆ KN 05 012 004 008 ಸ್ಲ್ಯಾಶ್ 317, 14 ದಿನ ಕೆಲಸ ಬೇಕು", "KN-05-012-004-008/317", None, 14),
    ("kn", "ಜಾಬ್ ಕಾರ್ಡ್ ಸಂಖ್ಯೆ KN 05 012 004 008 ಸ್ಲ್ಯಾಶ್ 17, ಜನವರಿ 15ರಿಂದ 14 ದಿನ ಕೆಲಸ ಬೇಕು", "KN-05-012-004-008/17",
     date(2027, 1, 15), 14),
])
def test_a_date_or_duration_said_after_the_card_is_not_part_of_it(lang, words, card, start, days):
    """The first point where the job card changed: in 1.6.1 "... बटा 112, 15 जनवरी से 14 दिन" gave the card
    BH-07-003-021-004/11215 (and no start date); "... स्लाश 317, 14 ದಿನ" gave /31714 (and no days)."""
    from app.nlu.extract import extract
    ex = extract(words, date(2026, 12, 13))
    assert (ex.job_card, ex.start_date, ex.days) == (card, start, days)


@pytest.mark.parametrize("lang", ["hi", "od", "te", "kn"])
def test_days_and_job_card_reach_every_document(client, demo_day, lang):
    sm = SAMPLES[lang]
    d = date(2027, 1, 15)
    words = sm["request"][0]["text"].format(**__import__("app.dialogue", fromlist=["_date_words"])._date_words(d, lang))
    card = {"hi": "BH-05-002-014-001/245", "od": "OR-12-004-019-003/56", "te": "AP-03-021-007-015/428",
            "kn": "KN-05-012-004-008/317"}[lang]
    r, readback = request_call(client, words, sm["village"][0]["text"], f"+91 90000 703{len(lang)}{ord(lang[0]) % 10}",
                               lang=lang, yes=sm["yes"]["text"], no=sm["no"]["text"])
    assert "14" in readback["en"] and card in readback["en"]  # the read-back the worker confirmed
    assert r["days"] == 14 and r["job_card"] == card  # the saved case
    _, text = pdf(client, r["urls"]["application_pdf"])
    assert card in text and re.search(r"\b14\b", text)
    # the panchayat refused it: the block-office application and the refusal complaint carry the same two values
    out = checkin(client, r["id"], "before", sm["refused"]["text"], sm["yes"]["text"])
    assert out["ended"], [m["en"] for m in out["agent"]]
    v = client.get(f"/api/requests/{r['id']}").json()
    for url in (v["urls"]["po_application_pdf"], v["urls"]["letters"]["refusal"]):
        _, text = pdf(client, url)
        assert card in text and re.search(r"\b14\b", text), url
        assert r["id"] in text


def test_an_llm_never_turns_14_days_into_15():
    asked = []

    def fake_llm(text, target, today, lang, **kw):  # a model that mixes up the date and the duration
        asked.append(target)
        return {"names": [{"name": "कमला देवी"}], "job_card": "BH-07-003-021-004/12", "village": None,
                "start_date": "2027-01-15", "days": 15}

    store = FakeStore()
    c = Call(store.services(llm=fake_llm), caller_id="+91 90000 70301")
    c.start()
    c.turn("हाँ")
    # two durations, the first an earlier job: the rules leave the choice to the LLM, which gives a number not said
    c.turn("मैं कमला देवी हूँ, जॉब कार्ड BH 07 003 021 004 बटा 112। पिछली बार दस दिन मिला था, इस बार पंद्रह जनवरी "
           "से चौदह दिन चाहिए।")
    assert asked and c.f["days"] is None and c.f["job_card"] == "BH-07-003-021-004/112"
    # a model that picks one of the durations said is believed
    store2 = FakeStore()
    c2 = Call(store2.services(llm=lambda **kw: {"days": 14}), caller_id="+91 90000 70302")
    c2.start()
    c2.turn("हाँ")
    c2.turn("मैं कमला देवी हूँ, जॉब कार्ड BH 07 003 021 004 बटा 112। पिछली बार दस दिन मिला था, इस बार पंद्रह जनवरी "
            "से चौदह दिन चाहिए।")
    assert c2.f["days"] == 14
    # with no duration said at all, the day of the date said is never taken for the days
    c3 = Call(FakeStore().services(llm=lambda **kw: {"days": 15}), caller_id="+91 90000 70303")
    c3.start()
    c3.turn("हाँ")
    c3.turn("मैं कमला देवी हूँ, जॉब कार्ड BH 07 003 021 004 बटा 112, पंद्रह जनवरी से काम चाहिए")
    assert c3.f["days"] is None
    from app import llm
    assert "पंद्रह" not in llm.SYSTEM and "duration is 15" not in llm.SYSTEM


# ---------------------------------------------------------------- 4. wage compensation and spoken deadlines
def test_wage_compensation_counts_the_days_beyond_the_16th_with_its_working(tmp_path):
    d = rules.wage_delay(date(2026, 12, 31), date(2027, 1, 25))
    assert d == {"day16": date(2027, 1, 16), "first": date(2027, 1, 17), "last": date(2027, 1, 25), "days": 9}
    assert rules.wage_compensation(3720, d["days"]) == 16.74
    # the repo's earlier example: closing 26 Dec, reported 21 Jan -> 12-21 Jan, 10 days, Rs 18.60
    assert rules.wage_delay(date(2026, 12, 26), date(2027, 1, 21))["days"] == 10
    rec = {"id": "KKR-0097", "status": "work_given", "state": "Bihar", "start_date": "2026-12-14", "days": 14,
           "days_worked": 12, "job_card": "BH-07-003-021-004/112", "due_date": "2026-12-29", "lang": "hi",
           "names": [{"name": "कमला देवी"}], "village": "सोनबरसा", "created_at": "2026-12-13T11:05:00+05:30",
           "case": {"wages": {"muster_closed_on": "2026-12-31", "reported_unpaid_on": "2027-01-25",
                              "unpaid_amount": 3720}}}
    out = letters.make_letter("wages", rec, tmp_path, S, today=date(2027, 1, 25))
    with pdfium.PdfDocument(out["wages"]) as doc:
        text = " ".join(doc[i].get_textpage().get_text_range() for i in range(len(doc)))
    assert "16.74" in text and "0.05%" in text and "1.86" in text  # Rs 3,720 x 0.05% = Rs 1.86 a day
    assert re.search(r"\b9\b", text) and "17" in text and "25" in text and "BH-07-003-021-004/112" in text


def test_each_spoken_deadline_says_which_deadline_it_is():
    from app import prompts as P
    work = P.render("still_time_work", "hi", date=P.slot("30 जनवरी"))["en"]
    wages = P.render("still_time_wages", "hi", date=P.slot("15 जनवरी"))["en"]
    assert "give you work" in work and "wages" not in work
    assert "pay your wages" in wages and "muster roll" in wages and "separate" in wages
    for lang in ("hi", "od", "te", "kn"):
        for key in ("still_time_work", "still_time_wages", "still_time_enquiry", "still_time_resolve", "wages_noted"):
            assert P.render(key, lang, date=P.slot("1"))["text"]


def test_a_wage_call_before_the_wage_deadline_names_the_wage_deadline(client, demo_day):
    r, _ = request_call(client, GEETA, "चंदनपुर", "+91 90000 70401")
    rid = r["id"]
    checkin(client, rid, "due", "हाँ", "चौदह दिन")
    client.put(f"/api/requests/{rid}/case", json={"muster_closed_on": "2027-01-31"})
    # the wages call, made before the wages are due (15 days after the muster roll closed)
    out = checkin(client, rid, "wages", "नहीं", jump=False)
    said = " ".join(m["en"] for m in out["agent"])
    assert "The last date to pay your wages is" in said and "15 February" in said and "give you work" not in said


# ---------------------------------------------------------------- 5. district letter, appeal, label, reg no
def complaint_then_district_letter(c):
    r, _ = request_call(c, KAMLA, "सोनबरसा", "+91 90000 70501")
    rid = r["id"]
    out = checkin(c, rid, "due", "नहीं", "हाँ")
    assert "grievance" in out["letter"]
    out = checkin(c, rid, "resolve", "नहीं")
    assert "escalation" in out["letter"]
    return c.get(f"/api/requests/{rid}").json()


def test_the_district_letter_is_a_draft_until_it_is_sent(client, demo_day):
    v = complaint_then_district_letter(client)
    rid = v["id"]
    esc = next(s for s in v["steps"] if s["key"] == "escalated")
    assert esc["sent"] is False and esc["state"] != "done"
    drafted = date.fromisoformat(v["case"]["escalation"]["drafted_on"])
    bad = client.put(f"/api/requests/{rid}/case", json={"escalation_sent_on": (drafted - timedelta(days=1)).isoformat()})
    assert bad.status_code == 400 and "before it was drafted" in bad.json()["detail"]
    ok = client.put(f"/api/requests/{rid}/case", json={"escalation_sent_on": drafted.isoformat()})
    assert ok.status_code == 200, ok.text
    esc = next(s for s in ok.json()["steps"] if s["key"] == "escalated")
    assert esc["sent"] is True and esc["state"] == "done"


def test_an_appeal_is_never_dated_before_its_order(client, demo_day, monkeypatch):
    v = complaint_then_district_letter(client)
    rid = v["id"]
    last = max(date.fromisoformat(c["t"][:10]) for c in v["checkins"])  # the demo date of the last call
    order = last + timedelta(days=1)  # Sandeep's case: a letter dated 9 Feb against an order of 10 Feb
    client.put(f"/api/requests/{rid}/case", json={"grievance_reg_no": "BR/2027/0042"})
    u = client.put(f"/api/requests/{rid}/case", json={"order_on": order.isoformat()})
    assert u.status_code == 200, u.text
    a = client.post(f"/api/requests/{rid}/letters/appeal")
    assert a.status_code == 200, a.text
    _, text = pdf(client, a.json()["urls"]["letters"]["appeal"])
    months = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]
    assert f"{order.day} {months[order.month - 1]} {order.year}" in text  # dated on the order's day (demo)
    assert "BR/2027/0042" in text
    steps = {s["key"]: s for s in a.json()["steps"]}
    assert steps["appeal"]["drafted"] is True and steps["appeal"]["state"] != "done"
    # an order dated before the complaint was submitted is refused
    filed = date.fromisoformat(a.json()["case"]["grievance"]["filed_on"])
    bad = client.put(f"/api/requests/{rid}/case", json={"order_on": (filed - timedelta(days=1)).isoformat()})
    assert bad.status_code == 400 and "before the complaint was submitted" in bad.json()["detail"]
    # without the demo tools, an order dated after today is refused with today's date in the reason
    monkeypatch.setattr(config, "DEMO_TOOLS", False)
    bad = client.put(f"/api/requests/{rid}/case", json={"order_on": (order + timedelta(days=60)).isoformat()})
    assert bad.status_code == 400 and "after today's date in the app" in bad.json()["detail"]


def test_the_registration_number_is_printed_once_entered(client, demo_day):
    v = complaint_then_district_letter(client)
    rid = v["id"]
    _, text = pdf(client, v["urls"]["letters"]["escalation"])
    assert "____" in text and "BR/2027/0099" not in text  # blank: the office gives it when the complaint is filed
    u = client.put(f"/api/requests/{rid}/case", json={"grievance_reg_no": "BR/2027/0099"})
    assert u.status_code == 200
    _, text = pdf(client, u.json()["urls"]["letters"]["escalation"])  # drafted again by itself
    assert "BR/2027/0099" in text
    assert next(s for s in u.json()["steps"] if s["key"] == "grievance")["reg_no"] == "BR/2027/0099"


def test_resolve_is_not_hal_plough_any_more():
    from pathlib import Path
    from app import prompts as P
    root = Path(main.__file__).resolve().parents[2] / "frontend" / "js"
    assert "s_resolve: 'हल'" not in (root / "i18n.js").read_text(encoding="utf-8")
    assert "s_resolve: 'ಪರಿಹಾರ'" not in (root / "i18n.js").read_text(encoding="utf-8")
    assert "['हल'," not in (root / "app.js").read_text(encoding="utf-8")
    hal = re.compile(r"(?<![ऀ-ॿ])हल(?![ऀ-ॿ])")
    assert not hal.search(str(letters.T["hi"])) and not hal.search(str({k: v.get("hi") for k, v in P.T.items()}))
