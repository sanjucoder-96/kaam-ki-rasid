"""v1.6.0 item 4: "the panchayat ignored or refused it", by voice and from the dashboard.

The least allowance in rupees (Sec. 11(2)) is said and printed with its working; the complaint is summed up before
the caller agrees to it; a refusal ("पंचायत ने आवेदन नहीं लिया") leads to an application straight to the block
office (Sch. II para 2(3)) and a complaint about the refusal, only after a yes; the helper's name, place and hours and
the weekly grievance day are said when set; a letter to the Ombudsperson can be drafted from the dashboard."""
from datetime import date

import pypdfium2 as pdfium
import pytest

from app import letters, main, pdfgen, rules
from app import prompts as P
from app.nlu.extract import extract
from test_clocks import at, checkin, due_of
from test_dialogue import FakeStore, made_receipt
from test_seal import check, client, make_receipt  # noqa: F401 - client is a fixture

S = rules.DEFAULT_SETTINGS
T = date(2026, 12, 13)


@pytest.fixture
def store():
    return FakeStore()


# ---------------------------------------------------------------- the allowance in rupees
def test_the_least_allowance_follows_section_11_2():
    rec = {"days": 14, "state": "Bihar"}
    e = rules.allowance_estimate(rec, S)
    assert e["amount"] == 14 * 300 / 4 == 1050 and e["half_days"] == 0
    e = rules.allowance_estimate({"days": 40, "state": "Karnataka"}, S)
    assert (e["quarter_days"], e["half_days"]) == (30, 10) and e["amount"] == 30 * 382 / 4 + 10 * 382 / 2
    assert rules.allowance_estimate({"days": 14, "state": "Nowhere"}, S) is None
    assert rules.allowance_estimate({"days": None, "state": "Bihar"}, S) is None


def test_no_work_by_the_due_date_says_the_amount_and_what_the_complaint_will_say(store):
    made_receipt(store)
    rec = store.reqs["KKR-0001"]
    at(store, due_of(store))
    k, r = checkin(store, "due", "नहीं")
    said = [m["en"] for m in r["agent"]]
    amount = int(rules.allowance_estimate(rec, S)["amount"])
    assert said[0].startswith("You may be eligible for an unemployment allowance.")
    assert f"at least {amount} rupees" in said[0] and f"{rec['days']} days you asked for" in said[0]
    assert said[1].startswith("If you say yes, the complaint will say that you asked for work on")
    assert said[2].startswith("Shall we prepare an allowance application and a complaint letter")
    assert not store.letters  # still nothing drafted before the yes


def test_a_complaint_already_under_way_gets_no_summary(store):
    made_receipt(store)
    at(store, due_of(store))
    checkin(store, "due", "नहीं", "हाँ")
    _, r = checkin(store, "due", "नहीं")
    assert not any("complaint will say" in m["en"] for m in r["agent"])


@pytest.mark.parametrize("lang", ["hi", "od", "te", "kn"])
def test_the_allowance_pdf_prints_the_working(tmp_path, lang):
    rec = {"id": "KKR-0097", "created_at": "2026-12-13T11:05:00+05:30", "lang": lang, "status": "overdue",
           "names": [{"name": "Sunita Devi", "rel": None}], "job_card": "BH-05-002-014-001/245", "village": "Rampur",
           "state": "Bihar", "start_date": "2026-12-14", "days": 40, "due_date": "2026-12-28", "phone": "+91 90000 1"}
    path = pdfgen.make_allowance(rec, tmp_path, S)["allowance_pdf"]
    pdf = pdfium.PdfDocument(path)
    text = pdf[0].get_textpage().get_text_range()
    assert len(pdf) == 1
    assert "2,250" in text and "1,500" in text and "3,750" in text  # 30 x 300 / 4, 10 x 300 / 2, together
    pdf.close()


# ---------------------------------------------------------------- hearing a refusal
@pytest.mark.parametrize("words", [
    "पंचायत ने आवेदन नहीं लिया", "मुखिया ने मना कर दिया", "पावती नहीं दी", "panchayat ne aavedan nahi liya",
    "नहीं, पंचायत वालों ने अर्जी लेने से मना कर दिया", "అర్జీ తీసుకోలేదు", "పంచాయతీ వాళ్ళు నిరాకరించారు",
    "ರಸೀದಿ ಕೊಡಲಿಲ್ಲ", "ಪಂಚಾಯಿತಿ ಅರ್ಜಿ ತೆಗೆದುಕೊಳ್ಳಲಿಲ್ಲ", "ଆବେଦନ ନେଲେ ନାହିଁ", "ପଞ୍ଚାୟତ ମନା କଲେ",
])
def test_refusals_are_heard_in_every_language(words):
    assert extract(words, T).refused


@pytest.mark.parametrize("words", [
    "नहीं मिला", "काम देने से मना कर दिया", "आवेदन ले लिया पर काम नहीं दिया", "काम नहीं मिला, पैसा भी नहीं",
    "रसीद मिल गई", "पని దొరకలేదు", "ಕೆಲಸ ಸಿಕ್ಕಿಲ್ಲ", "ନା", "मना", "फिर से बोलिए",
])
def test_no_work_or_other_answers_are_not_refusals(words):
    assert not extract(words, T).refused


def test_a_refusal_offers_the_block_office_and_drafts_only_after_a_yes(store):
    made_receipt(store)
    k, r = checkin(store, "before", "पंचायत ने आवेदन नहीं लिया")
    rec = store.reqs["KKR-0001"]
    said = [m["en"] for m in r["agent"]]
    assert r["state"] == "REFUSAL_OFFER" and not r["ended"]
    assert said[0].startswith("The panchayat must accept every application and give a dated receipt.")
    assert said[1].startswith("Shall we prepare the application for the block office")
    assert rec["case"]["refused"] == {"on": store.now.date().isoformat(), "via": "voice"}
    assert store.events == ["refused"] and not store.letters and rec["status"] == "waiting"
    r = k.turn("हाँ")
    rec = store.reqs["KKR-0001"]
    assert r["ended"] and r["letter"] == {"refusal": "KKR-0001-refusal.pdf"}
    assert r["po_application"] == {"po_application_pdf": "KKR-0001-po.pdf"} and rec["po_application_pdf"]
    assert rec["case"]["refusal"]["drafted_on"] == store.now.date().isoformat() and rec["shared_with_union"]
    assert [m["key"] for m in r["agent"]] == ["refusal_drafted", "goodbye"]


@pytest.mark.parametrize("answers", [("नहीं",), ("रहने दो",), ("समझ नहीं आया", "पता नहीं")])
def test_no_or_confusion_at_the_refusal_offer_drafts_nothing(store, answers):
    made_receipt(store)
    k, r = checkin(store, "before", "అర్జీ తీసుకోలేదు", *answers)
    rec = store.reqs["KKR-0001"]
    assert r["ended"] and not r.get("letter") and not store.letters and not rec.get("po_application_pdf")
    assert rec["case"]["refused"]["via"] == "voice"  # what the caller said is still on record


def test_silence_at_the_refusal_offer_drafts_nothing(store):
    made_receipt(store)
    k, r = checkin(store, "before", "ଆବେଦନ ନେଲେ ନାହିଁ")
    k.turn(None, event="no_speech")
    r = k.turn(None, event="no_speech")
    assert r["ended"] and not store.letters


def test_the_refusal_sample_is_offered_at_the_first_check_ins(store):
    made_receipt(store)
    k, r = checkin(store, "before")
    assert [s["en"] for s in k.suggestions()] == ["yes", "no", "panchayat refused it"]


# ---------------------------------------------------------------- the helper's details and the grievance day
def test_pickup_and_grievance_day_are_said_only_when_set(store):
    made_receipt(store)
    at(store, due_of(store))
    _, r = checkin(store, "due", "नहीं", "हाँ")
    assert not any(m["key"] in ("pickup", "grievance_day") for m in r["agent"])

    store2 = FakeStore()
    store2.settings = dict(S, helper={"name": "सुनीता दीदी", "place": "पंचायत भवन", "hours": "सुबह 10 से 1"},
                           grievance_day=0)
    c = made_receipt(store2)
    r = c.turn("हाँ")  # share with the union
    keys = [m["key"] for m in r["agent"]]
    assert keys[-2:] == ["pickup", "goodbye"] and "सुनीता दीदी" in r["agent"][-2]["text"]
    assert "पंचायत भवन, सुबह 10 से 1" in r["agent"][-2]["text"]
    at(store2, due_of(store2))
    _, r = checkin(store2, "due", "नहीं", "हाँ")
    keys = [m["key"] for m in r["agent"]]
    assert keys[-3:] == ["pickup", "grievance_day", "goodbye"] and "Monday" in r["agent"][-2]["en"]


def test_settings_take_the_helper_and_the_grievance_day():
    out = main.clean_settings({"helper": {"name": " Sunita ", "place": "Panchayat bhavan", "hours": "10-1"},
                               "grievance_day": 4})
    assert out == {"helper": {"name": "Sunita", "place": "Panchayat bhavan", "hours": "10-1"}, "grievance_day": 4}
    assert main.clean_settings({"grievance_day": None})["grievance_day"] is None
    for bad in ({"grievance_day": 7}, {"grievance_day": True}, {"grievance_day": "Monday"}, {"helper": "Sunita"}):
        with pytest.raises(main.HTTPException):
            main.clean_settings(bad)


# ---------------------------------------------------------------- the PDFs
@pytest.mark.parametrize("lang", ["hi", "od", "te", "kn"])
def test_the_new_letters_and_the_block_office_application_render(tmp_path, lang):
    rec = {"id": "KKR-0096", "created_at": "2026-12-13T11:05:00+05:30", "phone": "+91 98765 43210", "lang": lang,
           "status": "overdue", "names": [{"name": "Sunita Devi", "rel": None}], "job_card": "BH-05-002-014-001/245",
           "village": "Rampur", "state": "Bihar", "start_date": "2026-12-14", "days": 14, "due_date": "2026-12-28",
           "case": {"refused": {"on": "2026-12-20", "via": "voice"},
                    "grievance": {"filed_on": "2026-12-28", "reg_no": "BR/26/1"}}}
    verify = {"url": "https://example.org/v/KKR-0096?h=00&n=1", "base": "https://example.org",
              "code": "0123 4567 89AB CDEF", "line": 1}
    for kind in ("refusal", "ombudsperson", "grievance"):
        path = letters.make_letter(kind, rec, tmp_path, S, verify=verify, today=date(2027, 1, 12))[kind]
        pdf = pdfium.PdfDocument(path)
        text = "".join(pdf[i].get_textpage().get_text_range() for i in range(len(pdf)))
        assert 1 <= len(pdf) <= 2 and "DRAFT" in text and "0123 4567 89AB CDEF" in text, kind
        assert ("4(3)" if kind == "grievance" else "4(4)") in text, kind  # the grievance rules' duties
        if kind == "ombudsperson":
            assert "27" in text and "BR/26/1" in text and "29" in text
        if kind == "refusal":
            assert "2(3)" in text and "28(e)" in text
        pdf.close()
    path = pdfgen.make_application(rec, tmp_path, verify=verify, to_po=True)["po_application_pdf"]
    pdf = pdfium.PdfDocument(path)
    text = pdf[0].get_textpage().get_text_range()
    assert len(pdf) == 1 and "2(3)" in text and "KKR-0096" in text and path.endswith("-aavedan-po.pdf")
    pdf.close()


# ---------------------------------------------------------------- over HTTP
def turn(c, cid, text):
    return c.post(f"/api/calls/{cid}/turn", json={"transcript": text}).json()


def test_a_refusal_over_http_and_the_ombudsperson_letter(client):
    r = make_receipt(client, caller="+91 90000 32001")
    rid = r["id"]
    assert client.post(f"/api/requests/{rid}/letters/refusal").status_code == 400       # nothing refused yet
    assert client.post(f"/api/requests/{rid}/letters/ombudsperson").status_code == 400  # nothing late yet
    cid = client.post("/api/calls", json={"kind": "checkin", "request_id": rid, "which": "before"}).json()["call_id"]
    assert turn(client, cid, "पंचायत ने आवेदन नहीं लिया")["state"] == "REFUSAL_OFFER"
    v = turn(client, cid, "हाँ")
    assert v["ended"] and client.get(v["letter"]["refusal"]).content[:4] == b"%PDF"
    assert client.get(v["po_application"]["url"]).content[:4] == b"%PDF"
    rec = v["request"]
    assert rec["urls"]["po_application_pdf"].endswith("/files/application-po.pdf") and "po_application_pdf" not in rec
    assert rec["case"]["refused"]["via"] == "voice" and check(client, rec)["result"] == "ok"
    o = client.post(f"/api/requests/{rid}/letters/ombudsperson")
    assert o.status_code == 200 and client.get(o.json()["urls"]["letters"]["ombudsperson"]).content[:4] == b"%PDF"
