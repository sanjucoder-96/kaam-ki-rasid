"""v1.8.0: more phrases, each tested both ways.

The rule for every list in nlu/lexicon.py that these tests cover: a phrase counts only as the WHOLE answer, and only
at the kind of question it answers. So each phrase is tested where it must work AND where it must not (as a question,
inside a longer answer, at another question, or as a bare word such as "go", "not" or "right").
"""
from __future__ import annotations

import pytest

from app.dialogue import Call
from app.nlu.lexicon import CONSENT_IDENTITY_QUESTIONS, EXACT_AFFIRMATIONS, HEARING_CHECKS, WORK_REQUEST_ONLY, _replies
from test_confusion import due_call, keys
from test_dialogue import REQUEST, FakeStore

NEW_AFFIRMATIONS = [
    "yes please", "Yes sure", "yeah sure", "OK sure", "okay sure", "sure sure", "Sure thing", "sure go ahead",
    "ok go ahead", "okay, go ahead", "Please go ahead.", "go ahead please", "please proceed", "you can proceed",
    "you may proceed", "go on", "please go on", "carry on", "please continue", "you can continue", "Let's start",
    "lets start", "let us start", "please start", "start please", "you can start", "let's begin", "lets begin",
    "Certainly", "yes certainly", "of course yes", "yes, of course", "yes definitely", "yes absolutely",
    "That is correct", "that's correct", "thats correct", "Exactly", "exactly right", "all correct",
    "everything is correct", "all good", "looks good", "Perfect", "agreed", "I agree", "yes I agree", "I consent",
    "yes I consent", "I'm ready", "im ready", "I am ready", "ready", "yes ready",
    "श्योर", "ओके श्योर", "यस श्योर", "यस प्लीज़", "ऑलराइट", "गो अहेड", "ऑफ़ कोर्स", "ऑफ कोर्स", "करेक्ट", "प्रोसीड",
    "एब्सोल्यूटली", "डेफिनेटली", "परफेक्ट", "दैट्स राइट", "दैट्स करेक्ट",
]

NEW_IDENTITY = [
    ("hi", "Who is this?"), ("hi", "who is speaking?"), ("hi", "Who is calling?"), ("hi", "What is this?"),
    ("hi", "what is this call?"), ("hi", "What is this call about?"), ("hi", "what is this service?"),
    ("hi", "Is this a government service?"), ("hi", "is this government service"), ("hi", "is this a government scheme?"),
    ("hi", "is it government?"), ("hi", "is it a government service?"), ("hi", "are you government?"),
    ("hi", "are you from government?"), ("hi", "Are you from the panchayat?"), ("hi", "is this the panchayat?"),
    ("hi", "आप कौन?"), ("hi", "कौन बोल रहा है?"), ("hi", "कौन बोल रही है?"), ("hi", "आप कौन बोल रहे हैं?"),
    ("hi", "आप कहाँ से बोल रहे हैं?"), ("hi", "यह क्या है?"), ("hi", "ये क्या है?"), ("hi", "क्या यह पंचायत से है?"),
    ("hi", "kaun bol raha hai?"), ("hi", "kaun bol rahi hai"), ("hi", "aap kaun bol rahe hain?"), ("hi", "ye kya hai?"),
    ("hi", "yeh kya hai"),
    ("te", "మీరు ఎవరు?"), ("te", "ఎవరు మాట్లాడుతున్నారు?"), ("kn", "ನೀವು ಯಾರು?"), ("od", "ଆପଣ କିଏ?"),
    ("hi", "Why record?"), ("hi", "why recording?"), ("hi", "Why are you recording?"), ("hi", "why do you record?"),
    ("hi", "why will you record?"), ("hi", "why record this call?"), ("hi", "Why is this call recorded?"),
    ("hi", "why is it recorded?"), ("hi", "रिकॉर्ड क्यों?"), ("hi", "रिकॉर्ड क्यों करोगे?"), ("hi", "रिकॉर्ड क्यों करेंगे?"),
    ("hi", "रिकॉर्ड क्यों कर रहे हो?"), ("hi", "रिकॉर्ड क्यों कर रहे हैं?"), ("hi", "रिकॉर्डिंग क्यों?"),
    ("hi", "रिकार्ड क्यों?"), ("hi", "क्यों रिकॉर्ड करोगे?"), ("hi", "record kyon?"), ("hi", "record kyun?"),
    ("hi", "record kyu?"), ("hi", "record kyon karoge?"), ("hi", "record kyun karoge?"), ("hi", "record kyu karoge?"),
    ("hi", "recording kyun?"), ("hi", "recording kyon?"),
    # v1.8.1
    ("hi", "आप कौन हो?"), ("hi", "तुम कौन हो?"), ("hi", "आप लोग कौन हो?"), ("hi", "आप लोग कौन हैं?"), ("hi", "aap kaun ho?"),
    ("hi", "tum kaun ho"), ("hi", "aap log kaun ho?"), ("hi", "यह सरकारी है क्या?"), ("hi", "ये सरकारी है क्या?"),
    ("hi", "सरकारी है क्या?"), ("hi", "क्या ये सरकारी कॉल है?"), ("hi", "ye sarkari hai kya?"), ("hi", "yeh sarkari hai kya"),
    ("hi", "sarkari hai kya?"), ("hi", "Who are you people?"), ("hi", "who is it?"),
]

NEW_HEARING = [
    ("hi", "Hello?"), ("hi", "hello hello"), ("hi", "Hello, hello, hello"), ("hi", "Hello, can you hear me?"),
    ("hi", "hello hello can you hear me"), ("hi", "Can you hear me?"), ("hi", "are you there?"),
    ("hi", "Hello, are you there?"), ("hi", "is anyone there?"), ("hi", "hello is anyone there"), ("hi", "हेलो?"),
    ("hi", "हैलो"), ("hi", "हेलो हेलो"), ("hi", "हैलो हैलो"), ("hi", "हलो"), ("hi", "हेलो, सुनाई दे रहा है?"),
    ("hi", "सुनाई दे रहा है?"), ("hi", "आवाज़ आ रही है?"), ("hi", "आवाज आ रही है"), ("hi", "मेरी आवाज़ आ रही है?"),
    ("hi", "क्या आप सुन रहे हैं?"), ("hi", "सुन रहे हो?"), ("hi", "आप सुन रहे हो?"), ("hi", "hello sun rahe ho?"),
    ("hi", "sun rahe ho"), ("hi", "awaaz aa rahi hai?"), ("hi", "awaz aa rahi hai"), ("hi", "aawaz aa rahi hai?"),
    ("te", "హలో?"), ("te", "హలో హలో"), ("kn", "ಹಲೋ?"), ("kn", "ಹಲೋ ಹಲೋ"), ("od", "ହେଲୋ?"), ("od", "ହେଲୋ ହେଲୋ"),
]

NEW_WORK_ONLY = [
    ("hi", "I need work"), ("hi", "need work"), ("hi", "I want work."), ("hi", "We need work"), ("hi", "I need a job"),
    ("hi", "i want a job"), ("hi", "I need job"), ("hi", "need a job"), ("hi", "I am looking for work"),
    ("hi", "I'm looking for work"), ("hi", "looking for work"), ("hi", "Give me work"), ("hi", "please give me work"),
    ("hi", "I need some work"), ("hi", "I need work, please"),
    ("hi", "मुझे काम चाहिए"), ("hi", "काम चाहिए"), ("hi", "हमें काम चाहिए।"), ("hi", "हमको काम चाहिए"),
    ("hi", "मुझको काम चाहिए"), ("hi", "काम दीजिए"), ("hi", "काम दो"), ("hi", "मुझे काम दीजिए"), ("hi", "हमें काम दीजिए"),
    ("hi", "मुझे रोजगार चाहिए"), ("hi", "रोजगार चाहिए"), ("hi", "मुझे नौकरी चाहिए"), ("hi", "नौकरी चाहिए"),
    ("hi", "mujhe kaam chahiye"), ("hi", "Kaam chahiye"), ("hi", "hame kaam chahiye"), ("hi", "hamein kaam chahiye"),
    ("hi", "humein kaam chahiye"), ("hi", "hume kaam chahiye"), ("hi", "humko kaam chahiye"),
    ("hi", "hamko kaam chahiye"), ("hi", "kaam do"), ("hi", "kaam dijiye"), ("hi", "mujhe kaam dijiye"),
    ("hi", "rozgar chahiye"), ("hi", "mujhe naukri chahiye"),
    ("te", "నాకు పని కావాలి"), ("te", "పని కావాలి"), ("te", "మాకు పని కావాలి"), ("te", "నాకు పని ఇవ్వండి"),
    ("kn", "ನನಗೆ ಕೆಲಸ ಬೇಕು"), ("kn", "ಕೆಲಸ ಬೇಕು"), ("kn", "ನಮಗೆ ಕೆಲಸ ಬೇಕು"), ("kn", "ನನಗೆ ಕೆಲಸ ಕೊಡಿ"),
    ("od", "ମୋତେ କାମ ଦରକାର"), ("od", "କାମ ଦରକାର"), ("od", "ଆମକୁ କାମ ଦରକାର"), ("od", "ମୋତେ କାମ ଦିଅନ୍ତୁ"),
]


def started(lang="hi") -> Call:
    c = Call(FakeStore().services(), lang=lang)
    c.start()
    return c


def at_details(lang="hi") -> Call:
    """A call that has consent and is at the first details question."""
    c = started(lang)
    assert c.turn({"hi": "हाँ", "te": "అవును", "kn": "ಹೌದು", "od": "ହଁ"}[lang])["state"] == "REQUEST"
    return c


def at_readback() -> Call:
    """A call at the read-back ("I heard ... Is that right?"). REQUEST has no village, so it is given next."""
    c = at_details()
    assert c.turn(REQUEST)["focus"] == "village"
    assert c.turn("रामपुर")["state"] == "READBACK"
    return c


def test_every_listed_phrase_is_in_its_list():
    """The lists hold the phrases these tests use (normalised the same way), so a list edit can't drop one silently."""
    assert _replies(*NEW_AFFIRMATIONS) <= EXACT_AFFIRMATIONS
    assert _replies(*(t for _, t in NEW_IDENTITY)) <= CONSENT_IDENTITY_QUESTIONS
    assert _replies(*(t for _, t in NEW_WORK_ONLY)) <= WORK_REQUEST_ONLY
    assert _replies(*(t for _, t in NEW_HEARING)) <= HEARING_CHECKS


# ------------------------------------------------------------------ complete affirmations
@pytest.mark.parametrize("reply", NEW_AFFIRMATIONS)
def test_a_complete_affirmation_grants_consent(reply):
    c = started()
    assert c.turn(reply)["state"] == "REQUEST" and c.consent


@pytest.mark.parametrize("reply", NEW_AFFIRMATIONS)
def test_the_same_affirmation_asked_as_a_question_does_not(reply):
    c = started()
    assert c.turn(reply.rstrip(".") + "?")["state"] == "CONSENT" and not c.consent


@pytest.mark.parametrize("reply", ["Perfect", "go on", "That is correct", "ready", "ऑफ़ कोर्स", "exactly"])
def test_an_affirmation_is_never_a_village_or_a_name(reply):
    """At a details question a yes-word is not an answer: nothing is filled, the same question comes again."""
    c = at_details()
    assert c.turn(REQUEST)["focus"] == "village"
    r = c.turn(reply)
    assert r["focus"] == "village" and not c.f["village"]
    assert c.turn("रामपुर")["state"] == "READBACK"


@pytest.mark.parametrize("reply", ["That is correct", "looks good", "yes, of course", "परफेक्ट"])
def test_an_affirmation_confirms_the_read_back(reply):
    c = at_readback()
    assert c.turn(reply)["state"] in ("SHARE", "PAUSE_OFFER") and c.request_id


@pytest.mark.parametrize("reply", ["go", "not", "right", "start", "begin", "please", "of", "all", "good",
                                   "start from Monday", "go to the panchayat", "not ready", "not correct",
                                   "is that correct?", "that is not correct", "I am not ready"])
def test_bare_words_and_longer_answers_never_become_a_yes(reply):
    c = started()
    c.turn(reply)
    assert not c.consent


@pytest.mark.parametrize("reply", ["not correct", "that is not correct", "not ready"])
def test_a_negated_affirmation_at_the_read_back_does_not_save(reply):
    c = at_readback()
    c.turn(reply)
    assert not c.request_id


# ------------------------------------------------------------------ "who are you?" / "why record?" at consent
@pytest.mark.parametrize("lang,reply", NEW_IDENTITY)
def test_a_question_about_us_at_consent_is_answered(lang, reply):
    c = started(lang)
    r = c.turn(reply)
    assert r["state"] == "CONSENT" and not c.consent
    assert keys(r) == ["consent_identity", "consent_simple"]
    assert all(m["lang"] == lang for m in r["agent"])
    assert c.turn({"hi": "हाँ", "te": "అవును", "kn": "ಹೌದು", "od": "ହଁ"}[lang])["state"] == "REQUEST" and c.consent


MID_CALL = [("hi", "आप कौन हो?"), ("hi", "यह सरकारी है क्या?"), ("hi", "Who are you?"), ("hi", "Why record?"),
            ("hi", "kaun bol raha hai?"), ("te", "మీరు ఎవరు?"), ("kn", "ನೀವು ಯಾರು?"), ("od", "ଆପଣ କିଏ?")]


@pytest.mark.parametrize("lang,reply", MID_CALL)
def test_v181_a_question_about_us_mid_call_is_answered_then_the_same_question(lang, reply):
    """v1.8.1: at the details questions too (it was "Sorry, I didn't understand" and a strike)."""
    c = at_details(lang)
    r = c.turn(reply)
    assert keys(r) == ["consent_identity", "request"] and r["state"] == "REQUEST"
    assert all(m["lang"] == lang for m in r["agent"])
    assert not any(c.failures.values())


def test_v181_a_question_about_us_at_a_single_question_repeats_that_question():
    c = at_details()
    assert c.turn(REQUEST)["focus"] == "village"
    r = c.turn("आप कौन हो?")
    assert keys(r) == ["consent_identity", "ask_village"] and r["focus"] == "village" and not c.f["village"]
    assert c.turn("रामपुर")["state"] == "READBACK"


def test_v181_a_question_about_us_is_free_twice_per_question():
    c = at_details()
    assert keys(c.turn("आप कौन हो?")) == ["consent_identity", "request"]
    assert keys(c.turn("who are you?")) == ["consent_identity", "request"]
    r = c.turn("why record?")
    assert "consent_identity" not in keys(r) and not r["ended"]


@pytest.mark.parametrize("reply", ["who are you?", "आप कौन हो?", "Why record?"])
def test_v181_a_question_about_us_at_the_read_back_is_not_a_yes(reply):
    c = at_readback()
    r = c.turn(reply)
    assert "consent_identity" not in keys(r) and not c.request_id


@pytest.mark.parametrize("reply", ["who are you, I need work from tomorrow", "why record my village name Rampur"])
def test_an_identity_question_inside_a_longer_answer_is_not_matched(reply):
    c = started()
    r = c.turn(reply)
    assert "consent_identity" not in keys(r)


# ------------------------------------------------------------------ "I need work" at the details question
@pytest.mark.parametrize("lang,reply", NEW_WORK_ONLY)
def test_i_need_work_moves_on_to_the_name_without_a_strike(lang, reply):
    """Before 1.8.0: "Sorry, I didn't understand" and a strike. Now: straight on to "What is your name?"."""
    c = at_details(lang)
    r = c.turn(reply)
    assert r["state"] == "ASK" and r["focus"] == "names" and not r["ended"]
    assert keys(r) == ["ask_names"]
    assert all(m["lang"] == lang for m in r["agent"])
    assert not any(c.failures.values())


def test_i_need_work_is_free_a_few_times_then_counts_as_not_understood():
    c = at_details()
    for reply in ("I need work", "मुझे काम चाहिए", "kaam chahiye"):
        r = c.turn(reply)
        assert keys(r) == ["ask_names"] and r["focus"] == "names"
    assert not any(c.failures.values())
    r = c.turn("need work")
    assert "not_understood" in keys(r) and not r["ended"]


def test_i_need_work_at_a_follow_up_question_repeats_that_question():
    c = at_details()
    assert c.turn(REQUEST)["focus"] == "village"
    r = c.turn("I need work")
    assert r["focus"] == "village" and keys(r) == ["ask_village"] and not c.f["village"]


@pytest.mark.parametrize("reply", ["मुझे 14 दिन काम चाहिए", "I need work for 14 days", "kaam chahiye kal se"])
def test_an_answer_with_details_in_it_is_still_read(reply):
    c = at_details()
    c.turn(reply)
    assert c.f["days"] == 14 or c.f["start_date"]


@pytest.mark.parametrize("reply", ["I need work", "मुझे काम चाहिए"])
def test_i_need_work_is_not_a_yes_at_consent(reply):
    c = started()
    c.turn(reply)
    assert not c.consent


def test_i_need_work_is_not_an_answer_at_a_follow_up_call():
    """At "did the work come?" "I need work" is not a yes and never seals the receipt either way."""
    st, rid, c = due_call()
    c.turn("I need work")
    assert st.reqs[rid]["status"] not in ("work_given", "overdue")


# ------------------------------------------------------------------ v1.8.1: "hello, can you hear me?"
@pytest.mark.parametrize("lang,reply", NEW_HEARING)
def test_v181_hello_can_you_hear_me_repeats_the_consent_question(lang, reply):
    c = started(lang)
    r = c.turn(reply)
    assert r["state"] == "CONSENT" and not c.consent
    assert keys(r) == ["repeat_lead", "consent"]
    assert all(m["lang"] == lang for m in r["agent"])


@pytest.mark.parametrize("reply", ["Hello, can you hear me?", "हेलो?", "आवाज़ आ रही है?"])
def test_v181_hello_at_the_details_question_repeats_it_without_a_strike(reply):
    c = at_details()
    r = c.turn(reply)
    assert keys(r) == ["repeat_lead", "request"] and r["state"] == "REQUEST"
    assert not any(c.failures.values())


@pytest.mark.parametrize("reply,field", [("hello, my name is Ramesh", "names"), ("हेलो, गाँव रामपुर", "village")])
def test_v181_hello_inside_a_real_answer_does_not_hide_it(reply, field):
    c = at_details()
    c.turn(reply)
    assert c.f[field]


@pytest.mark.parametrize("reply", ["hello, yes", "हेलो, हाँ"])
def test_v181_hello_with_a_yes_is_a_yes(reply):
    c = started()
    assert c.turn(reply)["state"] == "REQUEST" and c.consent


def test_v181_hello_at_the_read_back_never_saves():
    c = at_readback()
    r = c.turn("hello?")
    assert keys(r)[0] == "repeat_lead" and not c.request_id
