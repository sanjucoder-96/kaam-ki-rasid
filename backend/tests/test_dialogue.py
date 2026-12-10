from datetime import date, datetime, timedelta, timezone

import pytest

from app.dialogue import Call, Services
from app.rules import DEFAULT_SETTINGS

IST = timezone(timedelta(hours=5, minutes=30))
NOW = datetime(2026, 11, 29, 10, 30, tzinfo=IST)
REQUEST = ("मैं रमेश हूँ, मेरा जॉब कार्ड नंबर BH 05 002 014 001 / 245 है। "
           "मुझे और मेरी पत्नी सुनीता को 1 दिसंबर से 14 दिन काम चाहिए।")


class FakeStore:
    def __init__(self, now=NOW):
        self.reqs, self.sms, self.n = {}, [], 0
        self.now = now
        self.events, self.letters = [], []
        self.demo_date = None
        self.settings = DEFAULT_SETTINGS  # v1.6.0: a test can give the helper's details

    def services(self, llm=None):
        def next_id():
            self.n += 1
            return f"KKR-{self.n:04d}"

        def update(rid, ch):
            self.reqs[rid].update(ch)

        def add_checkin(rid, checkin, changes=None):
            rec = self.reqs.get(rid)
            if rec is None:
                return None
            rec.update(changes or {})
            rec["checkins"] = list(rec.get("checkins") or []) + [checkin]
            return rec

        def delete(phone):
            gone = [k for k, v in self.reqs.items() if v["phone"] == phone]
            for k in gone:
                del self.reqs[k]
            return len(gone)

        def sms(phone, text, reason):
            item = {"phone": phone, "text": text, "reason": reason}
            self.sms.append(item)
            return item

        def update_case(rid, changes, event):
            rec = self.reqs.get(rid)
            if rec is None:
                return None
            case = dict(rec.get("case") or {})
            for k, v in changes.items():
                if isinstance(v, dict) and isinstance(case.get(k), dict):
                    case[k] = {**case[k], **v}
                elif v is None:
                    case.pop(k, None)
                else:
                    case[k] = v
            rec["case"] = case
            self.events.append(event)
            return rec

        def make_letter(kind, rec):
            self.letters.append(kind)
            return {kind: f"{rec['id']}-{kind}.pdf"}

        return Services(
            now=lambda: self.now, settings=lambda: self.settings, next_receipt_id=next_id,
            save_request=lambda r: self.reqs.__setitem__(r["id"], dict(r)), update_request=update,
            get_request=lambda rid: self.reqs.get(rid), add_checkin=add_checkin, update_case=update_case,
            delete_phone_data=delete, add_sms=sms,
            make_application=lambda r, to_po=False: ({"po_application_pdf": f"{r['id']}-po.pdf"} if to_po
                                                     else {"application_pdf": f"{r['id']}.pdf"}),
            make_allowance=lambda r: {"allowance_pdf": f"{r['id']}-allowance.pdf"}, make_letter=make_letter,
            llm_extract=llm, demo_date=self.demo_date)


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
    assert rec["due_date"] == "2026-12-16"  # Dec 1 advance start + 15 days
    assert rec["phone"] == "+91 90000 00001"
    r = c.turn("हाँ")
    assert r["ended"] and store.reqs["KKR-0001"]["shared_with_union"]
    # v1.5.0: no "we will remind you" (nothing sends reminders by itself): what to do if the work doesn't come
    assert any(m["roman"] == "16 December tak kaam milna chahiye. Na mile, to union ke saathi ko bataiye."
               for m in r["agent"])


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
    assert rec["start_date"] == "2027-01-06" and rec["due_date"] == "2027-01-21"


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
    assert r["state"] == "DELETE_CONFIRM" and not r.get("deleted") and store.reqs
    assert r["agent"][-1]["roman"].startswith("Kya aap sach mein")
    r = c2.turn("हाँ")
    assert r["ended"] and r["deleted"] and not store.reqs


def test_delete_my_data_needs_a_yes(store):
    c, _ = new_call(store)
    c.turn("हाँ"); c.turn(REQUEST); c.turn("रामपुर"); c.turn("हाँ")
    c2, _ = new_call(store)
    c2.turn("हाँ")
    r = c2.turn("मेरा डेटा हटाओ")
    r = c2.turn("ना")
    assert not r.get("ended") and store.reqs and r["state"] == "REQUEST"
    assert r["agent"][0]["roman"] == "Theek hai, kuch nahi hataya gaya."
    # unclear twice also keeps the data
    r = c2.turn("मेरा डेटा हटाओ")
    r = c2.turn("रामपुर")
    assert r["state"] == "DELETE_CONFIRM"
    r = c2.turn("रामपुर")
    assert not r.get("ended") and store.reqs and r["state"] == "REQUEST"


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


ODIA_REQ = "ମୋ ନାମ ରମେଶ, ଜବ୍ କାର୍ଡ ନମ୍ବର OR 12 004 019 003 ସ୍ଲାସ 56, ଗାଁ ରାମପୁର, 1 ଡିସେମ୍ବର ରୁ 14 ଦିନ କାମ ଦରକାର"


def test_odia_words_never_switch_a_hindi_call(store):
    """1.4.0: the call's language is locked. Odia words in a Hindi call are understood, and answered in Hindi."""
    c, _ = new_call(store)
    r = c.turn("ହଁ")
    assert c.lang == "hi" and r["lang"] == "hi" and c.consent
    r = c.turn(ODIA_REQ)
    assert r["state"] == "READBACK" and r["lang"] == "hi" and c.lang == "hi"
    assert c.f["job_card"] == "OR-12-004-019-003/56"
    assert r["agent"][-1]["text"].startswith("मैंने सुना: ")
    said = r["agent"][-1]["text"]
    for n in c.f["names"]:  # the worker's own words (name, village) are read back as said
        said = said.replace(n["name"], "")
    said = said.replace(c.f["village"], "")
    assert not any("\u0b00" <= ch <= "\u0b7f" for ch in said), said


def test_an_odia_call_stays_odia(store):
    c, _ = new_call(store, lang="od")
    c.turn("ହଁ")
    r = c.turn(ODIA_REQ)
    assert r["state"] == "READBACK" and r["lang"] == "od"
    assert r["agent"][-1]["text"].startswith("ମୁଁ ଶୁଣିଲି")
    r = c.turn("हाँ")  # a Hindi "yes" in an Odia call: understood, and the call stays Odia
    assert c.lang == "od" and r["lang"] == "od" and r["state"] in ("SHARE", "PAUSE_OFFER")


def test_checkins(store):
    c, _ = new_call(store)
    c.turn("हाँ"); c.turn(REQUEST); c.turn("रामपुर"); c.turn("हाँ"); c.turn("ना")
    # 5 days before: no work yet
    k = Call(store.services(), kind="checkin", request_id="KKR-0001", which="before")
    r = k.start()
    assert r["agent"][0]["roman"].endswith("kaam mila?")
    r = k.turn("नहीं")
    assert r["ended"] and store.reqs["KKR-0001"]["status"] == "waiting"
    # due date: still no work -> allowance draft, contacts, never a promise of money; then a complaint offer
    due = date.fromisoformat(store.reqs["KKR-0001"]["due_date"])
    store.now = datetime.combine(due, NOW.timetz())
    k = Call(store.services(), kind="checkin", request_id="KKR-0001", which="due")
    k.start()
    r = k.turn("नहीं")
    # the "no work" answer is saved (red), but nothing is drafted until the worker says yes
    assert store.reqs["KKR-0001"]["status"] == "overdue" and not r.get("allowance")
    assert not store.reqs["KKR-0001"].get("allowance_pdf")
    assert "mil sakta hai" in r["agent"][0]["roman"]
    assert r["state"] == "GRIEVANCE_OFFER" and not r["ended"]
    r = k.turn("नहीं")  # opt-in: saying no prepares and sends nothing
    assert r["ended"] and not store.reqs["KKR-0001"].get("case") and not store.letters
    assert not store.reqs["KKR-0001"].get("allowance_pdf") and not r.get("allowance")
    assert "कुछ भी तैयार नहीं किया गया" in texts(r)
    # later: work given
    k = Call(store.services(), kind="checkin", request_id="KKR-0001", which="due")
    k.start()
    k.turn("हाँ")
    r = k.turn("बारह दिन")
    assert store.reqs["KKR-0001"]["status"] == "work_given" and store.reqs["KKR-0001"]["days_worked"] == 12


def test_llm_values_win_but_rules_validate(store):
    def fake_llm(text, target, today, lang, **kw):
        return {"names": [{"name": "रमेश"}], "job_card": "BH-05-002-014-001/245", "village": "रामपुर",
                "start_date": "2026-12-01", "days": 500}

    c = Call(store.services(llm=fake_llm), caller_id="+91 90000 00001")
    c.start(); c.turn("हाँ")
    r = c.turn("कुछ भी")
    assert c.extractor == "llm" and c.f["village"] == "रामपुर"
    assert r["agent"][0]["roman"] == "Din 1 se 125 ke beech hone chahiye."  # plain code rejects 500 days


def test_groq_partial_hindi_request_compared_with_rules(store, monkeypatch):
    from app import config, llm

    utterance = ("मेरा नाम रमेश है। पिछली बार दस दिन काम मिला था। इस बार पंद्रह दिन काम चाहिए। "
                 "गाँव रामपुर है। मेरा जॉब कार्ड BH-05-002-014-001/245 है।")
    def run(extractor):
        c = Call(store.services(llm=extractor))
        c.start()
        c.turn("हाँ")
        c.turn(utterance)
        return c

    baseline = run(None)
    assert baseline.f["days"] == 10
    monkeypatch.setattr(config, "LLM_PROVIDER", "openai")
    monkeypatch.setattr(config, "LLM_API_KEY", "test-key")
    monkeypatch.setattr(config, "LLM_BASE_URL", "https://api.groq.com/openai/v1")
    monkeypatch.setattr(config, "LLM_MODEL", "test-model")
    def response(url, headers, body, seconds):
        assert url == "https://api.groq.com/openai/v1/chat/completions"
        assert headers["Authorization"] == "Bearer test-key"
        assert body["messages"][-1]["content"] == utterance
        return {"choices": [{"message": {"content": '{"days":15,"village":"wrong","job_card":"XX-1-2/3"}'}}]}

    monkeypatch.setattr(llm, "_post", response)
    assisted = run(llm.extract)
    assert assisted.f["days"] == 15
    assert assisted.f["village"] == baseline.f["village"] == "रामपुर"
    assert assisted.f["job_card"] == baseline.f["job_card"] == "BH-05-002-014-001/245"
    assert not run(lambda **kw: None).f.get("days")


# ---------------------------------------------------------------- final-round hardening
def made_receipt(store):
    c, _ = new_call(store)
    c.turn("हाँ"); c.turn(REQUEST); c.turn("रामपुर")
    r = c.turn("हाँ")
    assert r["state"] == "SHARE"
    return c


def test_delete_unclear_audio_twice_keeps_data_and_saves_nothing_new(store):
    made_receipt(store)
    c2, _ = new_call(store)
    c2.turn("हाँ")
    c2.turn("मेरा डेटा हटाओ")
    r = c2.turn("", event="unclear")
    assert r["state"] == "DELETE_CONFIRM" and r["agent"][0]["roman"].startswith("Aawaz saaf nahi aayi")
    r = c2.turn("", event="unclear")
    # never an "incomplete" receipt, never a delete: back to the request, data intact
    assert r["state"] == "REQUEST" and not r.get("ended") and not r.get("receipt")
    assert list(store.reqs) == ["KKR-0001"] and store.reqs["KKR-0001"]["status"] == "waiting"
    assert r["agent"][0]["roman"] == "Theek hai, kuch nahi hataya gaya."


def test_delete_then_silence_after_the_receipt_keeps_it(store):
    c = made_receipt(store)
    r = c.turn("मेरा डेटा हटाओ")
    assert r["state"] == "DELETE_CONFIRM"
    r = c.turn(None, event="no_speech")
    assert r["repeated"] and r["agent"][-1]["roman"].startswith("Kya aap sach mein")
    r = c.turn(None, event="no_speech")
    # silence never deletes: the call ends the way the share question would (no copy to the union)
    assert r["ended"] and not r.get("deleted") and not r.get("sms")
    rec = store.reqs["KKR-0001"]
    assert not rec["shared_with_union"]
    assert any(t["who"] == "caller" and t["text"] == "हाँ" for t in rec["transcript"])  # proof transcript kept


def test_delete_confirm_follows_a_language_switch(store):
    c, _ = new_call(store)
    c.turn("हाँ")
    c.turn("मेरा डेटा हटाओ")
    r = c.set_language("od")
    assert r["state"] == "DELETE_CONFIRM" and r["agent"][-1]["text"].startswith("ଆପଣ ସତରେ")


def test_delete_from_a_checkin_call(store):
    made_receipt(store)
    k = Call(store.services(), kind="checkin", request_id="KKR-0001", which="due")
    k.start()
    r = k.turn("मेरा डेटा हटाओ")
    assert r["state"] == "DELETE_CONFIRM"
    r = k.turn("नहीं")
    assert r["state"] == "CHECKIN_ASK" and r["agent"][-1]["roman"].endswith("kaam mila?")
    k.turn("मेरा डेटा हटाओ")
    r = k.turn("हाँ")
    assert r["ended"] and r["deleted"] and not store.reqs


def test_photo_before_consent_does_not_skip_consent(store):
    c, _ = new_call(store)
    assert not c.accepts_photo()
    r = c.photo_uploaded("/tmp/card.jpg")
    assert r["state"] == "CONSENT" and r["agent"][0]["roman"] == "Abhi photo ki zaroorat nahi hai."
    assert c.f["job_card_photo"] is None and not c.consent


def test_photo_after_the_receipt_makes_no_second_receipt(store):
    c = made_receipt(store)
    assert not c.accepts_photo()
    r = c.photo_uploaded("/tmp/card.jpg")
    assert r["state"] == "SHARE" and list(store.reqs) == ["KKR-0001"]


def test_pdf_failure_still_saves_the_receipt(store):
    svc = store.services()

    def broken(rec):
        raise RuntimeError("font file missing")

    svc.make_application = broken
    c = Call(svc, caller_id="+91 90000 00001")
    c.start(); c.turn("हाँ"); c.turn(REQUEST); c.turn("रामपुर")
    r = c.turn("हाँ")
    assert r["state"] == "SHARE" and store.reqs["KKR-0001"]["status"] == "waiting"


def test_checkin_on_a_deleted_receipt_ends_politely(store):
    made_receipt(store)
    k = Call(store.services(), kind="checkin", request_id="KKR-0001", which="due")
    k.start()
    del store.reqs["KKR-0001"]  # deleted from the dashboard during the call
    r = k.turn("नहीं")
    assert r["ended"] and r["agent"][-1]["roman"] == "Dhanyavaad. Namaste."


def test_recover_asks_the_last_question_again(store):
    c, _ = new_call(store)
    c.turn("हाँ")
    r = c.recover()
    assert r["state"] == "REQUEST" and r["agent"][0]["roman"] == "Maaf kijiye, samajh nahi aaya."
    assert r["agent"][-1]["roman"].startswith("Apna naam, job card number")


def test_sample_replies_work_on_the_final_day():
    """On 13 Dec 2026 the sample Bihar pause (15 Dec - 5 Jan) starts in two days. The tap-to-send
    happy-path request must not walk into it, and the pause sample must."""
    st = FakeStore(now=datetime(2026, 12, 13, 11, 0, tzinfo=IST))
    c = Call(st.services(), caller_id="+91 90000 00001")
    c.start(); c.turn("हाँ")
    sample = c.suggestions()[0]["text"]
    assert "14 दिसंबर से" in sample
    c.turn(sample)
    r = c.turn("रामपुर")
    assert r["state"] == "READBACK"
    r = c.turn("हाँ")
    assert r["state"] == "SHARE"  # straight to the receipt, no pause offer
    assert st.reqs["KKR-0001"]["start_date"] == "2026-12-14" and st.reqs["KKR-0001"]["due_date"] == "2026-12-29"

    c2 = Call(st.services(), caller_id="+91 90000 00002")
    c2.start(); c2.turn("हाँ")
    c2.turn("मैं रमेश हूँ, जॉब कार्ड BH 05 002 014 001 बटा 245, गाँव रामपुर, 14 दिन")
    assert c2.pending == "start_date"
    opts = {o["en"]: o["text"] for o in c2.suggestions()}
    assert opts["a date"] == "14 दिसंबर से" and opts["date in farm pause"] == "15 दिसंबर से"
    c2.turn(opts["date in farm pause"])
    r = c2.turn("हाँ")
    assert r["state"] == "PAUSE_OFFER" and "6 January" in r["agent"][-1]["roman"]


def test_odia_sample_request_avoids_the_odisha_pause():
    st = FakeStore(now=datetime(2026, 12, 13, 11, 0, tzinfo=IST))
    c = Call(st.services(), caller_id="+91 90000 00001", lang="od")
    c.start(); c.turn("ହଁ")
    sample = c.suggestions()[0]["text"]
    assert "1 ଜାନୁଆରୀ ରୁ" in sample  # Odisha sample pause is 10-31 Dec
