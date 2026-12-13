from datetime import date

import pytest

from app.nlu.extract import extract
from app.nlu.normalize import tokenize
from app.nlu.numbers import parse_number_at
from app.nlu.translit import to_roman

TODAY = date(2026, 11, 29)  # a Sunday


def num(s):
    r = parse_number_at(tokenize(s), 0)
    return r[0] if r else None


@pytest.mark.parametrize("s,v", [
    ("14", 14), ("चौदह", 14), ("chaudah", 14), ("fourteen", 14), ("ଚଉଦ", 14), ("१४", 14), ("୧୪", 14),
    ("पंद्रह", 15), ("pandrah", 15), ("सवा सौ", 125), ("ek sau bees", 120), ("twenty one", 21),
    ("सौ", 100), ("पाँच", 5), ("पांच", 5), ("अड़तीस", 38),
])
def test_numbers(s, v):
    assert num(s) == v


SPEC_SENTENCE = ("मैं रमेश हूँ, मेरा जॉब कार्ड नंबर BH 05 002 014 001 / 245 है। "
                 "मुझे और मेरी पत्नी सुनीता को 1 दिसंबर से 14 दिन काम चाहिए।")


def test_spec_example_devanagari():
    ex = extract(SPEC_SENTENCE, TODAY)
    assert [n["name"] for n in ex.names] == ["रमेश", "सुनीता"]
    assert ex.names[1]["rel"] == "पत्नी"
    assert ex.job_card == "BH-05-002-014-001/245"
    assert ex.start_date == date(2026, 12, 1)
    assert ex.days == 14
    assert ex.village is None  # not said -> must be asked, never guessed


def test_spec_example_roman():
    s = ("Main Ramesh hoon, mera job card number BH 05 002 014 001 slash 245 hai. "
         "Mujhe aur meri patni Sunita ko 1st December se chaudah din kaam chahiye.")
    ex = extract(s, TODAY)
    assert [n["name"] for n in ex.names] == ["Ramesh", "Sunita"]
    assert ex.job_card == "BH-05-002-014-001/245"
    assert ex.start_date == date(2026, 12, 1)
    assert ex.days == 14


def test_job_card_spoken_letters_and_digit_words():
    ex = extract("जॉब कार्ड बीएच शून्य पाँच, शून्य शून्य दो, शून्य एक चार, शून्य शून्य एक, बटा दो चार पाँच", TODAY)
    # digit words with no pauses merge into one block that is split by the standard layout
    assert ex.job_card is not None and ex.job_card.startswith("BH-")


def test_job_card_long_block_split():
    ex = extract("job card JH 0300501200 1 bata 77", TODAY, target="job_card")
    assert ex.job_card is not None and ex.job_card.startswith("JH-")


def test_job_card_target_without_anchor():
    ex = extract("OR 12 004 019 003 / 56", TODAY, target="job_card")
    assert ex.job_card == "OR-12-004-019-003/56"


def test_job_card_bad():
    ex = extract("job card number pata nahi", TODAY)
    assert ex.job_card is None


@pytest.mark.parametrize("s,expected", [
    ("1 दिसंबर से", date(2026, 12, 1)),
    ("पहली दिसंबर से", date(2026, 12, 1)),
    ("1st December", date(2026, 12, 1)),
    ("ek tareekh se", date(2026, 12, 1)),
    ("5 तारीख से", date(2026, 12, 5)),
    ("agle somvar se", date(2026, 11, 30)),
    ("अगले सोमवार से", date(2026, 11, 30)),
    ("kal se", date(2026, 11, 30)),
    ("परसों से", date(2026, 12, 1)),
    ("दिसंबर की 10 तारीख", date(2026, 12, 10)),
    ("10/12", date(2026, 12, 10)),
    ("ଡିସେମ୍ବର 1 ରୁ", date(2026, 12, 1)),
    ("3 जनवरी", date(2027, 1, 3)),
    ("agle mahine ki 5 tareekh", date(2026, 12, 5)),
])
def test_dates(s, expected):
    assert extract(s, TODAY, target="start_date").start_date == expected


def test_bare_day_when_asked_for_date():
    assert extract("पांच", TODAY, target="start_date").start_date == date(2026, 12, 5)


@pytest.mark.parametrize("s,days", [
    ("14 दिन", 14), ("चौदह दिन", 14), ("fourteen days", 14), ("do hafte", 14), ("पंद्रह", 15), ("ek mahina", 30),
])
def test_days(s, days):
    assert extract(s, TODAY, target="days").days == days


@pytest.mark.parametrize("s,village", [
    ("रामपुर", "रामपुर"), ("मेरा गाँव रामपुर है", "रामपुर"), ("gaon Rampur", "Rampur"),
    ("Rampur gaon se hoon", "Rampur"), ("हमार गांव सोनपुर ह", "सोनपुर"), ("ରାମପୁର", "ରାମପୁର"),
])
def test_village(s, village):
    assert extract(s, TODAY, target="village").village == village


def test_village_from_main_pattern():
    ex = extract("मैं रामपुर से रमेश बोल रहा हूँ", TODAY)
    assert ex.village == "रामपुर"
    assert [n["name"] for n in ex.names] == ["रमेश"]


@pytest.mark.parametrize("s,names", [
    ("हमार नाम रमेश ह", ["रमेश"]),
    ("रमेश और सुनीता", ["रमेश", "सुनीता"]),
    ("mera naam Ramesh Kumar hai", ["Ramesh Kumar"]),
    ("ମୋ ନାମ ରମେଶ", ["ରମେଶ"]),
])
def test_names(s, names):
    assert [n["name"] for n in extract(s, TODAY, target="names").names] == names


@pytest.mark.parametrize("s,yn", [
    ("हाँ", "yes"), ("हां जी", "yes"), ("जी नहीं", "no"), ("ना", "no"), ("haan sahi hai", "yes"),
    ("theek nahi hai", "no"), ("ହଁ", "yes"), ("ନା", "no"), ("नाहीं", "no"), ("शुरू करें", "yes"),
])
def test_yes_no(s, yn):
    assert extract(s, TODAY).yes_no == yn


def test_correction_utterance():
    ex = extract("ना, पंद्रह दिन", TODAY)
    assert ex.yes_no == "no" and ex.days == 15


def test_flags():
    assert extract("mera data hatao", TODAY).delete_request
    assert extract("मेरा डेटा हटा दो", TODAY).delete_request
    assert extract("मेरा OTP 4455 है", TODAY).sensitive
    assert extract("राशन कार्ड का क्या हुआ", TODAY).off_topic
    assert extract("कुछ गलत नहीं", TODAY).nothing_wrong
    assert extract("ଓଡ଼ିଆରେ କୁହନ୍ତୁ", TODAY).script_lang == "od"
    assert extract("আমার নাম রমেশ", TODAY).script_lang == "other"


def test_mentions():
    assert "days" in extract("दिन गलत है", TODAY).mentions
    assert "village" in extract("गाँव गलत है", TODAY).mentions
    assert "job_card" in extract("job card galat hai", TODAY).mentions


@pytest.mark.parametrize("s,r", [
    ("रामपुर", "Rampur"), ("रमेश", "Ramesh"), ("सुनीता", "Sunita"), ("कमला", "Kamla"), ("दिसंबर", "Disambar"),
    ("झारखंड", "Jharkhand"), ("लक्ष्मी", "Lakshmi"),
])
def test_translit(s, r):
    assert to_roman(s) == r


def test_job_card_spoken_digit_words_with_commas():
    ex = extract("मेरा जॉब कार्ड नंबर बी एच, शून्य पाँच, शून्य शून्य दो, शून्य एक चार, शून्य शून्य एक, बटा दो चार पाँच है।", TODAY)
    assert ex.job_card == "BH-05-002-014-001/245"


@pytest.mark.parametrize("s,days", [("फोर्टीन डेज़", 14), ("फिफ्टीन दिन", 15)])
def test_english_numbers_in_devanagari(s, days):
    assert extract(s, TODAY, target="days").days == days


def test_english_month_in_devanagari():
    assert extract("दिसेंबर 5 से", TODAY, target="start_date").start_date == date(2026, 12, 5)
