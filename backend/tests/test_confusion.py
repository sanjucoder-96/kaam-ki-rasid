"""v1.5.0: "I didn't understand", "say that again" and "work came, wages didn't" are never read as a no."""
from datetime import date, datetime

import pytest

from app.dialogue import Call
from app.nlu.extract import extract
from test_dialogue import NOW, REQUEST, FakeStore

D = date(2026, 12, 13)

CONFUSED = [("hi", "समझ नहीं आया"), ("hi", "नहीं समझा"), ("hi", "पता नहीं"), ("hi", "samajh nahi aaya"),
            ("hi", "नहीं, समझ नहीं आया"), ("hi", "हाँ, पता नहीं"), ("te", "అర్థం కాలేదు"), ("te", "తెలియదు"),
            ("kn", "ಅರ್ಥ ಆಗಲಿಲ್ಲ"), ("kn", "ಗೊತ್ತಿಲ್ಲ"), ("od", "ବୁଝିପାରିଲି ନାହିଁ"), ("od", "ଜାଣିନି")]
CONFUSED += [("hi", "yaad nahi"), ("hi", "मुझे याद नहीं है"), ("hi", "not sure")]
REPEAT = [("hi", "फिर से बोलिए"), ("hi", "फिर से बोलिए ना"), ("hi", "दोबारा"), ("hi", "phir se boliye"),
          ("hi", "क्या"), ("te", "మళ్ళీ చెప్పండి"), ("kn", "ಮತ್ತೆ ಹೇಳಿ"), ("od", "ପୁଣି କୁହନ୍ତୁ")]
MIXED = [("hi", "काम मिला पर पैसा नहीं मिला"), ("hi", "kaam mila par paisa nahi mila"), ("hi", "मिला, पर पैसा नहीं"),
         ("te", "పని దొరికింది కానీ డబ్బులు రాలేదు"), ("kn", "ಕೆಲಸ ಸಿಕ್ಕಿತು ಆದರೆ ಹಣ ಬಂದಿಲ್ಲ"),
         ("od", "କାମ ମିଳିଲା କିନ୍ତୁ ଟଙ୍କା ମିଳିନି")]


def receipt(st: FakeStore) -> str:
    c = Call(st.services(), caller_id="+91 90000 00001")
    c.start(); c.turn("हाँ"); c.turn(REQUEST); c.turn("रामपुर"); r = c.turn("हाँ")
    if r["state"] == "PAUSE_OFFER":
        c.turn("हाँ")
    c.turn("हाँ")
    return c.request_id


def due_call(lang="hi", which="due"):
    st = FakeStore(now=NOW)
    rid = receipt(st)
    st.now = datetime.combine(date.fromisoformat(st.reqs[rid]["due_date"]), NOW.timetz())
    c = Call(st.services(), kind="checkin", request_id=rid, which=which, lang=lang)
    c.start()
    return st, rid, c


def keys(r):
    return [m["key"] for m in r["agent"]]


@pytest.mark.parametrize("lang,text", CONFUSED)
def test_confusion_is_never_a_no(lang, text):
    ex = extract(text, D)
    assert ex.confused and ex.yes_no is None


@pytest.mark.parametrize("text,yes_no", [("नहीं, समझ गया", "no"), ("हाँ समझ गया", "yes"),
                                         ("काम नहीं मिला, पता नहीं क्यों", "no"), ("मिल गया", "yes"),
                                         ("मिला नहीं", "no"), ("ಇಲ್ಲ", "no"), ("ନାହିଁ", "no")])
def test_real_answers_around_confusion_words_still_count(text, yes_no):
    ex = extract(text, D)
    assert ex.yes_no == yes_no and not ex.confused


@pytest.mark.parametrize("lang,text", REPEAT)
def test_say_again_is_a_repeat(lang, text):
    ex = extract(text, D)
    assert ex.repeat and ex.yes_no is None


def test_work_again_is_not_a_repeat():
    assert not extract("फिर से काम चाहिए", D).repeat


@pytest.mark.parametrize("lang,text", CONFUSED)
def test_confusion_at_consent_asks_more_simply_then_hands_to_a_person(lang, text):
    st = FakeStore()
    c = Call(st.services(), lang=lang)
    c.start()
    r = c.turn(text)
    assert not r["ended"] and keys(r) == ["confused_lead", "consent_simple"]
    r = c.turn(text)
    assert r["ended"] and keys(r) == ["consent_confused_end"] and not st.reqs and not st.sms
    assert "SMS" not in r["agent"][0]["en"]


@pytest.mark.parametrize("lang,text", REPEAT)
def test_say_again_repeats_the_question_without_counting_it(lang, text):
    st = FakeStore()
    c = Call(st.services(), lang=lang)
    c.start()
    for _ in range(2):
        r = c.turn(text)
        assert not r["ended"] and keys(r) == ["repeat_lead", "consent"]
    r = c.turn("हाँ")
    assert r["state"] == "REQUEST"


def test_the_third_say_again_counts_as_confusion():
    st = FakeStore()
    c = Call(st.services())
    c.start()
    c.turn("फिर से बोलिए"); c.turn("फिर से बोलिए")
    r = c.turn("फिर से बोलिए")
    assert keys(r) == ["confused_lead", "consent_simple"] and not r["ended"]


def test_confusion_at_the_read_back_is_not_a_correction():
    st = FakeStore()
    c = Call(st.services())
    c.start(); c.turn("हाँ"); r = c.turn(REQUEST)
    if r["state"] != "READBACK":
        r = c.turn("रामपुर")
    assert r["state"] == "READBACK"
    r = c.turn("समझ नहीं आया")
    assert r["state"] == "READBACK" and "what_wrong" not in keys(r)


@pytest.mark.parametrize("lang,text", CONFUSED)
def test_confusion_at_the_due_date_seals_nothing(lang, text):
    st, rid, c = due_call(lang)
    r = c.turn(text)
    assert keys(r) == ["confused_lead", "checkin_simple"]
    assert st.reqs[rid]["status"] != "overdue" and not st.reqs[rid].get("checkins")
    r = c.turn(text)
    assert r["ended"] and keys(r) == ["checkin_confused_end"]
    assert not st.reqs[rid].get("checkins") and st.reqs[rid]["callback_requested"] is True


def test_after_confusion_a_plain_no_still_works():
    st, rid, c = due_call()
    c.turn("समझ नहीं आया")
    r = c.turn("नहीं")
    assert st.reqs[rid]["status"] == "overdue" and r["state"] == "GRIEVANCE_OFFER"


@pytest.mark.parametrize("reply", ["Sure", "go ahead", "Of course."])
def test_complete_affirmation_can_grant_consent(reply):
    c = Call(FakeStore().services())
    c.start()
    assert c.turn(reply)["state"] == "REQUEST"
    assert c.consent


@pytest.mark.parametrize("reply", ["Can I go?", "Sure?"])
def test_questions_do_not_grant_consent(reply):
    c = Call(FakeStore().services())
    c.start()
    assert c.turn(reply)["state"] == "CONSENT"
    assert not c.consent


@pytest.mark.parametrize("lang,reply", [("hi", "Who are you?"), ("hi", "क्या यह सरकारी है?"),
                                       ("od", "Is this government?"), ("te", "Is this government?"),
                                       ("kn", "Is this government?")])
def test_identity_question_explains_service_before_asking_again(lang, reply):
    c = Call(FakeStore().services(), lang=lang)
    c.start()
    r = c.turn(reply)
    assert r["state"] == "CONSENT" and not c.consent
    assert keys(r) == ["consent_identity", "consent_simple"]
    assert all(m["lang"] == lang for m in r["agent"])


def test_thats_right_confirms_readback_but_cannot_fill_village():
    c = Call(FakeStore().services())
    c.start()
    c.turn("हाँ")
    assert c.turn(REQUEST)["focus"] == "village"
    assert c.turn("That's right.")["focus"] == "village"
    assert not c.f["village"]
    assert c.turn("रामपुर")["state"] == "READBACK"
    assert c.turn("That’s right.")["state"] in ("SHARE", "PAUSE_OFFER")


def test_not_yet_records_no_work_on_a_due_date_checkin():
    st, rid, c = due_call()
    assert c.turn("Not yet.")["state"] == "GRIEVANCE_OFFER"
    assert st.reqs[rid]["status"] == "overdue"


@pytest.mark.parametrize("lang,text", MIXED)
def test_work_came_but_wages_didnt_goes_to_the_wage_path(lang, text):
    st, rid, c = due_call(lang)
    r = c.turn(text)
    assert r["state"] == "CHECKIN_DAYS"
    r = c.turn("दस दिन")
    assert r["ended"] and "wages_noted" in keys(r)
    rec = st.reqs[rid]
    assert rec["status"] == "work_given" and rec["checkins"][-1]["wages_unpaid"] is True
    assert rec["case"]["wages"]["reported_unpaid_on"] == c.today.isoformat()
    assert "wages_reported" in st.events and rec["callback_requested"] is True


def test_money_without_work_gets_one_question_about_the_work():
    st, rid, c = due_call()
    r = c.turn("पैसा नहीं मिला")
    assert keys(r) == ["checkin_clarify_work"] and not st.reqs[rid].get("checkins")
    r = c.turn("हाँ")
    assert r["state"] == "CHECKIN_DAYS"
    r = c.turn("पाँच दिन")
    assert "wages_noted" in keys(r) and st.reqs[rid]["checkins"][-1]["days"] == 5


def test_money_without_work_then_no_work_is_the_allowance_path():
    st, rid, c = due_call()
    c.turn("पैसा नहीं मिला")
    r = c.turn("नहीं")
    assert r["state"] == "GRIEVANCE_OFFER" and st.reqs[rid]["status"] == "overdue"


def test_no_work_and_no_money_is_a_plain_no():
    st, rid, c = due_call()
    r = c.turn("काम भी नहीं मिला, पैसा भी नहीं")
    assert r["state"] == "GRIEVANCE_OFFER"


def test_at_the_wages_call_work_came_but_wages_didnt_is_a_no():
    st, rid, c = due_call()
    c.turn("हाँ"); c.turn("दस दिन")
    st.reqs[rid]["case"] = {"wages": {"muster_closed_on": "2026-11-01"}}
    w = Call(st.services(), kind="checkin", request_id=rid, which="wages")
    w.start()
    r = w.turn("काम मिला पर पैसा नहीं मिला")
    assert st.reqs[rid]["checkins"][-1]["answer"] == "no" and "wages" in st.letters and r["ended"]


@pytest.mark.parametrize("said,card", [
    ("जॉब कार्ड BH 05 002 014 001 बटा थर्टी वन", "BH-05-002-014-001/31"),
    ("जॉब कार्ड BH 05 002 014 001 बटा इकतीस", "BH-05-002-014-001/31"),
    ("जॉब कार्ड BH 05 002 014 001 बटा दो सौ पैंतालीस", "BH-05-002-014-001/245"),
    ("जॉब कार्ड BH 05 002 014 001 बटा दो चार पाँच", "BH-05-002-014-001/245"),
    ("जॉब कार्ड BH 05 002 014 001 / 245", "BH-05-002-014-001/245"),
])
def test_the_family_number_after_the_slash_can_be_said_in_words(said, card):
    assert extract(said, D).job_card == card


# ---------------------------------------------------------------- v1.5.0 follow-up: never a name or a village either
FIELD_QUESTION_WORDS = {
    "hi": ["समझ नहीं आया", "पता नहीं", "फिर से बोलिए", "दोबारा बोलिए", "धीरे बोलिए"],
    "roman": ["samajh nahi aaya", "phir se boliye"],
    "te": ["అర్థం కాలేదు", "మళ్ళీ చెప్పండి"],
    "kn": ["ಗೊತ್ತಿಲ್ಲ", "ಮತ್ತೆ ಹೇಳಿ"],
    "od": ["ବୁଝିପାରିଲି ନାହିଁ", "ପୁଣି କୁହନ୍ତୁ"],
}


@pytest.mark.parametrize("form,said", [(k, w) for k, ws in FIELD_QUESTION_WORDS.items() for w in ws])
def test_confusion_or_say_again_is_never_taken_as_the_village(form, said):
    st = FakeStore()
    c = Call(st.services(), caller_id="+91 90000 00001", lang="hi" if form == "roman" else form)
    c.start(); c.turn("हाँ"); r = c.turn(REQUEST)
    assert r["focus"] == "village"
    r = c.turn(said)
    assert c.f["village"] is None and r["state"] == "ASK" and r["focus"] == "village" and not r["ended"]


@pytest.mark.parametrize("said", ["समझ नहीं आया", "फिर से बोलिए", "पता नहीं"])
def test_confusion_or_say_again_is_never_taken_as_a_name(said):
    st = FakeStore()
    c = Call(st.services(), caller_id="+91 90000 00001")
    c.start(); c.turn("हाँ")
    r = c.turn("मुझे काम चाहिए")
    assert r["state"] == "ASK" and r["focus"] == "names"
    r = c.turn(said)
    assert c.f["names"] == [] and r["state"] == "ASK" and r["focus"] == "names"


def test_confused_twice_at_the_name_question_hands_over_gently():
    st = FakeStore()
    c = Call(st.services(), caller_id="+91 90000 00001")
    c.start(); c.turn("हाँ"); c.turn("मुझे काम चाहिए")
    c.turn("समझ नहीं आया")
    r = c.turn("समझ नहीं आया")
    # an incomplete receipt and the offer of a call back, never a receipt with the name "समझ"
    assert r["state"] == "CALLBACK" and st.reqs[c.request_id]["status"] == "incomplete"
    assert st.reqs[c.request_id]["names"] == []


def test_a_real_answer_after_confusion_words_still_counts():
    st = FakeStore()
    c = Call(st.services(), caller_id="+91 90000 00001")
    c.start(); c.turn("हाँ"); c.turn(REQUEST)
    c.turn("पता नहीं, रामपुर")  # "I don't know... Rampur": the village is still heard
    assert c.f["village"] == "रामपुर"
