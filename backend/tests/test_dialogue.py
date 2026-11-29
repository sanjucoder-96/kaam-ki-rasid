from datetime import date, datetime, timedelta, timezone

import pytest

from app.dialogue import Call, Services
from app.rules import DEFAULT_SETTINGS

IST = timezone(timedelta(hours=5, minutes=30))
NOW = datetime(2026, 11, 29, 10, 30, tzinfo=IST)
REQUEST = ("मैं रमेश हूँ, मेरा जॉब कार्ड नंबर BH 05 002 014 001 / 245 है। "
           "मुझे और मेरी पत्नी सुनीता को 1 दिसंबर से 14 दिन काम चाहिए।")


class FakeStore:
    def __init__(self):
        self.reqs, self.sms, self.n = {}, [], 0

    def services(self, llm=None):
        def next_id():
            self.n += 1
            return f"KKR-{self.n:04d}"

        def update(rid, ch):
            self.reqs[rid].update(ch)

        def delete(phone):
            gone = [k for k, v in self.reqs.items() if v["phone"] == phone]
            for k in gone:
                del self.reqs[k]
            return len(gone)

        def sms(phone, text, reason):
            item = {"phone": phone, "text": text, "reason": reason}
            self.sms.append(item)
            return item

        return Services(
            now=lambda: NOW, settings=lambda: DEFAULT_SETTINGS, next_receipt_id=next_id,
            save_request=lambda r: self.reqs.__setitem__(r["id"], dict(r)), update_request=update,
            get_request=lambda rid: self.reqs.get(rid), delete_phone_data=delete, add_sms=sms,
            make_application=lambda r: {"application_pdf": f"{r['id']}.pdf"},
            make_allowance=lambda r: {"allowance_pdf": f"{r['id']}-allowance.pdf"}, llm_extract=llm)


@pytest.fixture
def store():
    return FakeStore()


def new_call(store, **kw):
    c = Call(store.services(), caller_id="+91 90000 00001", **kw)
    r = c.start()
    return c, r


def texts(r):
    return " ".join(m["text"] for m in r["agent"])


def speaks(r):
    return " ".join(m["speak"] for m in r["agent"])


def test_happy_path_matches_spec(store):
    c, r = new_call(store)
    assert "शुरू करें?" in texts(r) and r["state"] == "CONSENT"
    r = c.turn("हाँ")
    assert r["state"] == "REQUEST" and r["start_recording"]
    r = c.turn(REQUEST)
    # village was not said -> asked alone, with the spec's line
    assert r["state"] == "ASK" and r["focus"] == "village"
    assert r["agent"][-1]["roman"] == "Aapka gaon kaunsa hai?"
    r = c.turn("रामपुर")
    assert r["state"] == "READBACK"
    rb = r["agent"][-1]
    assert rb["roman"].startswith("Maine suna: Ramesh aur Sunita, gaon Rampur, 1 December, Mangalvar, se 14 din.")
    assert "बी, एच। शून्य, पाँच। शून्य, शून्य, दो" in rb["speak"]  # job card one group at a time, digit by digit
    assert rb["text"].endswith("सही है?")
    r = c.turn("हाँ, सही है")
    assert r["state"] == "SHARE"
    assert r["receipt"]["id"] == "KKR-0001"
    assert "रसीद नंबर KKR-0001" in texts(r)
    assert "के के आर, शून्य शून्य शून्य एक" in speaks(r)
    assert r["agent"][-1]["roman"] == "Copy mazdoor union ko bhejein?"
    rec = store.reqs["KKR-0001"]
    assert rec["due_date"] == "2026-12-14"  # 29 Nov + 15 days (later than 1 Dec)
    assert rec["phone"] == "+91 90000 00001"
    r = c.turn("हाँ")
    assert r["ended"] and store.reqs["KKR-0001"]["shared_with_union"]
    assert any(m["roman"] == "14 December tak kaam milna chahiye. Hum yaad dilayenge." for m in r["agent"])


def test_share_only_on_yes(store):
    c, _ = new_call(store)
    c.turn("हाँ"); c.turn(REQUEST); c.turn("रामपुर"); c.turn("हाँ")
    r = c.turn("ना")
    assert r["ended"] and not store.reqs["KKR-0001"]["shared_with_union"]


def test_correction_changes_only_that_field(store):
    c, _ = new_call(store)
    c.turn("हाँ"); c.turn(REQUEST); c.turn("रामपुर")
    r = c.turn("ना, पंद्रह दिन")
    assert r["state"] == "FIELD_CONFIRM" and r["agent"][-1]["roman"] == "Theek hai, 15 din. Sahi hai?"
    assert c.f["village"] == "रामपुर" and c.f["start_date"] == date(2026, 12, 1)
    r = c.turn("हाँ")
    assert r["state"] == "ANYTHING_ELSE"
    r = c.turn("नहीं")
    assert r["state"] == "SHARE" and store.reqs["KKR-0001"]["days"] == 15


def test_kya_galat_hai_then_reask_field(store):
    c, _ = new_call(store)
    c.turn("हाँ"); c.turn(REQUEST); c.turn("रामपुर")
    r = c.turn("ना")
    assert r["agent"][-1]["roman"] == "Kya galat hai?"
    r = c.turn("गाँव गलत है")
    assert r["state"] == "ASK" and r["focus"] == "village"
    r = c.turn("सोनपुर")
    assert r["state"] == "FIELD_CONFIRM" and c.f["village"] == "सोनपुर"
    c.turn("हाँ")
    r = c.turn("कुछ नहीं")
    assert r["state"] == "SHARE"


def test_consent_no_saves_nothing(store):
    c, _ = new_call(store)
    r = c.turn("ना")
    assert r["ended"] and r["deleted"] and not store.reqs


def test_farm_season_pause(store):
    c, _ = new_call(store)
    c.turn("हाँ")
    c.turn(REQUEST.replace("1 दिसंबर", "20 दिसंबर"))
    c.turn("रामपुर")
    r = c.turn("हाँ")
    assert r["state"] == "PAUSE_OFFER"
    assert "5 January" in r["agent"][-1]["roman"] and "6 January" in r["agent"][-1]["roman"]
    r = c.turn("हाँ")
    assert r["state"] == "SHARE"
    rec = store.reqs["KKR-0001"]
    assert rec["start_date"] == "2027-01-06" and rec["due_date"] == "2027-01-06"


def test_silence_repeats_once_then_ends_with_sms(store):
    c, _ = new_call(store)
    c.turn("हाँ")
    r = c.turn(None, event="no_speech")
    assert r["repeated"] and not r["ended"]
    r = c.turn(None, event="no_speech")
    assert r["ended"] and r["sms"] and store.sms[0]["reason"] == "silence"


def test_two_failed_tries_saves_incomplete_and_offers_callback(store):
    c, _ = new_call(store)
    c.turn("हाँ"); c.turn(REQUEST)
    r = c.turn("", event="unclear")
    assert r["agent"][0]["roman"].startswith("Aawaz saaf nahi aayi")
    assert r["agent"][-1]["roman"] == "Aapka gaon kaunsa hai?"
    r = c.turn("", event="unclear")
    assert r["state"] == "CALLBACK" and store.reqs["KKR-0001"]["status"] == "incomplete"
    r = c.turn("हाँ")
    assert r["ended"] and store.reqs["KKR-0001"]["callback_requested"]


def test_job_card_photo_before_giving_up(store):
    c, _ = new_call(store)
    c.turn("हाँ")
    c.turn("मैं रमेश हूँ, गाँव रामपुर, 1 दिसंबर से 14 दिन")
    assert c.pending == "job_card"
    c.turn("पता नहीं")
    r = c.turn("मालूम नहीं")
    assert r["state"] == "JOBCARD_PHOTO" and r["offer_photo"]
    r = c.turn("हाँ")
    assert r["await_photo"] and not r["listen"]
    r = c.photo_uploaded("/tmp/card.jpg")
    assert r["state"] == "READBACK" and "फ़ोटो से जाँचा जाएगा" in r["agent"][-1]["text"]


def test_delete_my_data(store):
    c, _ = new_call(store)
    c.turn("हाँ"); c.turn(REQUEST); c.turn("रामपुर"); c.turn("हाँ")
    assert store.reqs
    c2, _ = new_call(store)
    c2.turn("हाँ")
    r = c2.turn("मेरा डेटा हटाओ")
    assert r["ended"] and r["deleted"] and not store.reqs


def test_never_store_otp(store):
    c, _ = new_call(store)
    c.turn("हाँ")
    r = c.turn("मेरा ओटीपी 4455 है")
    assert "OTP" in r["agent"][0]["roman"]
    assert all("4455" not in t["text"] for t in c.transcript)


def test_validation_messages(store):
    c, _ = new_call(store)
    c.turn("हाँ")
    r = c.turn("मैं रमेश हूँ, जॉब कार्ड BH 05 002 014 001, गाँव रामपुर, 1 दिसंबर से 200 दिन")
    assert r["agent"][0]["roman"] == "Din 1 se 125 ke beech hone chahiye." and c.pending == "days"
    c2, _ = new_call(store)
    c2.turn("हाँ")
    r = c2.turn("मैं रमेश हूँ, 5 नवंबर से 10 दिन")
    assert r["agent"][0]["roman"] == "Yeh tareekh beet chuki hai."


def test_off_topic(store):
    c, _ = new_call(store)
    c.turn("हाँ")
    r = c.turn("मेरी पेंशन कब आएगी")
    assert "union" in r["agent"][0]["roman"] and r["focus"] == "names"


def test_odia_switches_prompts(store):
    c, _ = new_call(store)
    c.turn("ହଁ")
    assert c.lang == "od"
    r = c.turn("ମୋ ନାମ ରମେଶ, ଜବ୍ କାର୍ଡ ନମ୍ବର OR 12 004 019 003 ସ୍ଲାସ 56, ଗାଁ ରାମପୁର, 1 ଡିସେମ୍ବର ରୁ 14 ଦିନ କାମ ଦରକାର")
    assert r["state"] == "READBACK" and r["lang"] == "od"
    assert r["agent"][-1]["text"].startswith("ମୁଁ ଶୁଣିଲି")
    assert c.f["job_card"] == "OR-12-004-019-003/56"


def test_checkins(store):
    c, _ = new_call(store)
    c.turn("हाँ"); c.turn(REQUEST); c.turn("रामपुर"); c.turn("हाँ"); c.turn("ना")
    # 5 days before: no work yet
    k = Call(store.services(), kind="checkin", request_id="KKR-0001", which="before")
    r = k.start()
    assert r["agent"][0]["roman"].endswith("kaam mila?")
    r = k.turn("नहीं")
    assert r["ended"] and store.reqs["KKR-0001"]["status"] == "waiting"
    # due date: still no work -> allowance draft, contacts, never a promise of money
    k = Call(store.services(), kind="checkin", request_id="KKR-0001", which="due")
    k.start()
    r = k.turn("नहीं")
    assert store.reqs["KKR-0001"]["status"] == "overdue" and r["allowance"]["allowance_pdf"]
    assert "mil sakta hai" in r["agent"][0]["roman"]
    # later: work given
    k = Call(store.services(), kind="checkin", request_id="KKR-0001", which="due")
    k.start()
    k.turn("हाँ")
    r = k.turn("बारह दिन")
    assert store.reqs["KKR-0001"]["status"] == "work_given" and store.reqs["KKR-0001"]["days_worked"] == 12


def test_llm_values_win_but_rules_validate(store):
    def fake_llm(text, target, today, lang):
        return {"names": [{"name": "रमेश"}], "job_card": "BH-05-002-014-001/245", "village": "रामपुर",
                "start_date": "2026-12-01", "days": 500}

    c = Call(store.services(llm=fake_llm), caller_id="+91 90000 00001")
    c.start(); c.turn("हाँ")
    r = c.turn("कुछ भी")
    assert c.extractor == "llm" and c.f["village"] == "रामपुर"
    assert r["agent"][0]["roman"] == "Din 1 se 125 ke beech hone chahiye."  # plain code rejects 500 days
