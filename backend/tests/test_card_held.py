"""v1.6.0 item 7: "कार्ड मुखिया जी के पास है": the job card is with the mukhiya (the panchayat, a mate ...).

The call carries on without the number and the worker leaves with a dated receipt. The due date is fixed when a helper
adds the card number later, counted from the day the worker asked; the number goes in as a line of its own in the
record book, so the receipt's check page stays green. A letter asks the block office to return the card or issue a new
one within 15 days (Sch. II para 1(4))."""
from datetime import date, timedelta

import pytest

from app import letters, main, rules
from app.nlu.extract import extract
from test_dialogue import FakeStore, new_call, texts
from test_seal import HI_MONTHS, check, client, make_receipt, what  # noqa: F401 - client is a fixture

TODAY = date(2026, 12, 9)


@pytest.mark.parametrize("text,target,role", [
    ("कार्ड मुखिया जी के पास है", None, "head"),
    ("मुखिया जी के पास है", "job_card", "head"),
    ("जॉब कार्ड मुखिया ने रख लिया है", None, "head"),
    ("कार्ड पंचायत में जमा है", None, "panchayat"),
    ("पंचायत में है", "job_card", "panchayat"),
    ("card mukhiya ke paas hai", None, "head"),
    ("mukhiya ji ne rakh liya", "job_card", "head"),
    ("मुखिया ने कार्ड नहीं दिया", None, "head"),
    ("मेरा कार्ड ठेकेदार के पास है", None, "other"),
    ("कार्ड मुखिया के पास है, नंबर पता नहीं", "job_card", "head"),
    ("सेवक के पास है", "job_card", "staff"),
    ("కార్డు సర్పంచ్ దగ్గర ఉంది", None, "head"),
    ("జాబ్ కార్డు పంచాయతీలో ఉంది", None, "panchayat"),
    ("సర్పంచ్ కార్డు ఇవ్వలేదు", None, "head"),
    ("ಕಾರ್ಡ್ ಪಂಚಾಯಿತಿಯಲ್ಲಿ ಇದೆ", None, "panchayat"),
    ("ಕಾರ್ಡ್ ಅಧ್ಯಕ್ಷರ ಬಳಿ ಇದೆ", None, "head"),
    ("ಪಿಡಿಒ ಹತ್ತಿರ ಇದೆ", "job_card", "staff"),
    ("କାର୍ଡ ସରପଞ୍ଚଙ୍କ ପାଖରେ ଅଛି", None, "head"),
    ("ଜବ କାର୍ଡ ପଞ୍ଚାୟତରେ ଅଛି", None, "panchayat"),
    ("ସରପଞ୍ଚ ରଖିଛନ୍ତି", "job_card", "head"),
])
def test_the_card_is_with_someone_else_in_four_languages(text, target, role):
    assert extract(text, TODAY, target=target).card_held == role


@pytest.mark.parametrize("text,target", [
    ("कार्ड मुखिया के पास नहीं है", "job_card"),   # not with the mukhiya
    ("मेरे पास कार्ड नहीं है", "job_card"),          # no holder named
    ("मुखिया ने कार्ड दिया था", None),               # the mukhiya gave it (to the worker)
    ("सर्पंच दगर लेदु", "job_card"),
    ("సర్పంచ్ దగ్గర లేదు", "job_card"),
    ("पंचायत ने आवेदन नहीं लिया", None),             # a refusal of the application, not the card
    ("मुखिया जी के पास है", None),                    # no card named and no card question asked
    ("फिर से बोलिए", "job_card"),
])
def test_not_the_card_with_someone_else(text, target):
    assert extract(text, TODAY, target=target).card_held is None


ASK_NO_CARD = "मैं सीता देवी हूँ। मुझे 1 दिसंबर से 10 दिन काम चाहिए।"


def _held_call(store, **kw):
    c, _ = new_call(store, **kw)
    c.turn("हाँ")
    r = c.turn(ASK_NO_CARD)
    assert r["state"] == "ASK" and r["focus"] == "job_card"
    r = c.turn("कार्ड मुखिया जी के पास है")
    assert r["agent"][0]["key"] == "card_held_noted" and r["focus"] == "village"
    assert r["agent"][0]["roman"].startswith("Koi baat nahi. Card ke bina bhi aapki maang aaj ki tareekh se darj hogi")
    r = c.turn("रामपुर")
    assert r["state"] == "READBACK"
    assert "जॉब कार्ड: पंचायत के पास है, नंबर बाद में जुड़ेगा। सही है?" in r["agent"][-1]["text"]
    return c, r


def test_a_held_card_still_gives_a_dated_receipt():
    store = FakeStore()
    c, _ = _held_call(store)
    r = c.turn("हाँ")
    assert r["state"] == "SHARE" and r["receipt"]["id"] == "KKR-0001"
    rec = store.reqs["KKR-0001"]
    assert rec["status"] == "incomplete" and rec["incomplete_reason"] == "card_held" and rec["card_holder"] == "head"
    assert rec["job_card"] is None and rec["due_date"] is None and rec["created_at"].startswith("2026-11-29")
    assert rec["start_date"] == "2026-12-01" and rec["days"] == 10 and rec["village"] == "रामपुर"
    assert "रसीद नंबर KKR-0001" in texts(r)  # the usual "recorded, receipt number ..."
    r = c.turn("हाँ")
    keys = [m["key"] for m in r["agent"]]
    assert r["ended"] and "deadline" not in keys and keys[-2:] == ["card_held_next", "goodbye"]
    assert r["agent"][-2]["roman"].startswith("Card number judte hi kaam ki aakhiri tareekh tay hogi, aaj se ginkar.")
    assert not rules.has_clock(rec) and rules.effective_due(rec) is None and rules.case_steps(rec, {}, TODAY) == []


def test_the_held_card_in_the_first_answer_and_on_the_phone():
    store = FakeStore()
    c, _ = new_call(store, channel="phone")
    c.turn("हाँ")
    r = c.turn("मैं सीता देवी, जॉब कार्ड मुखिया जी के पास है, एक दिसंबर से 10 दिन काम चाहिए")
    assert r["agent"][0]["key"] == "card_held_noted" and r["focus"] == "village"
    c.turn("रामपुर")
    r = c.turn("हाँ")
    assert r["state"] == "SHARE" and store.reqs["KKR-0001"]["incomplete_reason"] == "card_held"
    assert r["agent"][0]["key"] == "proof_phone"


def test_a_number_after_all_makes_an_ordinary_receipt():
    store = FakeStore()
    c, _ = _held_call(store)
    r = c.turn("जॉब कार्ड नंबर BH 05 002 014 001 / 245 है")
    assert r["state"] == "FIELD_CONFIRM"
    c.turn("हाँ")
    r = c.turn("नहीं")
    assert r["state"] == "SHARE"
    rec = store.reqs["KKR-0001"]
    assert rec["status"] == "waiting" and rec["job_card"] == "BH-05-002-014-001/245" and rec["due_date"]
    assert not rec.get("incomplete_reason") and "card_holder" not in rec


def test_a_telugu_caller_says_the_sarpanch_has_it():
    store = FakeStore()
    c, _ = new_call(store, lang="te")
    c.turn("అవును")
    r = c.turn("నా పేరు సీత. డిసెంబర్ ఒకటి నుండి పది రోజులు పని కావాలి.")
    assert r["focus"] == "job_card"
    r = c.turn("కార్డు సర్పంచ్ దగ్గర ఉంది")
    assert r["agent"][0]["key"] == "card_held_noted" and r["agent"][0]["lang"] == "te"
    assert r["focus"] == "village"


def test_the_card_question_twice_unclear_still_offers_the_photo_on_the_web():
    store = FakeStore()
    c, _ = new_call(store)
    c.turn("हाँ")
    c.turn(ASK_NO_CARD)
    c.turn("कुछ")
    r = c.turn("कुछ और")
    assert r["state"] == "JOBCARD_PHOTO"
    r = c.turn("नहीं, कार्ड तो मुखिया के पास है")  # at the photo offer: the card is held, the call goes on
    assert r["agent"][0]["key"] == "card_held_noted" and r["focus"] == "village"


# ------------------------------------------------------------------ over HTTP: the helper adds the number later
def _held_receipt(c, caller="+91 90000 44001") -> dict:
    cid = c.post("/api/calls", json={"lang": "hi", "caller_id": caller}).json()["call_id"]
    t = lambda **kw: c.post(f"/api/calls/{cid}/turn", json=kw).json()  # noqa: E731
    t(transcript="हाँ")
    d = main.now().date() + timedelta(days=2)
    t(transcript=f"मैं सीता देवी हूँ। मुझे {d.day} {HI_MONTHS[d.month - 1]} से 10 दिन काम चाहिए।")
    t(transcript="कार्ड मुखिया जी के पास है")
    t(transcript="रामपुर")
    r = t(transcript="हाँ")
    if r["state"] == "PAUSE_OFFER":
        r = t(transcript="हाँ")
    assert r["state"] == "SHARE", r["state"]
    rid = r["receipt"]["id"]
    assert t(transcript="नहीं")["ended"]
    return c.get(f"/api/requests/{rid}").json()


def test_the_helper_adds_the_card_number_later(client):
    v = _held_receipt(client)
    rid = v["id"]
    assert v["card_held"] is True and v["due_date"] is None and v["display_status"] == "incomplete"
    assert v["checkins_open"] == {} and v["steps"] == [] and v["urls"]["application_pdf"]
    assert client.put(f"/api/requests/{rid}/case", json={"stamped_on": v["created_at"][:10]}).status_code == 400
    # the letter asking the block office to return the card can be drafted straight away
    d = client.post(f"/api/requests/{rid}/letters/card_return")
    assert d.status_code == 200 and client.get(d.json()["urls"]["letters"]["card_return"]).content[:4] == b"%PDF"
    for bad in ("", "12345", "BH-05-002"):
        assert client.put(f"/api/requests/{rid}/card", json={"job_card": bad}).status_code == 400
    u = client.put(f"/api/requests/{rid}/card", json={"job_card": "bh 05 002 014 001/245"})
    assert u.status_code == 200
    v2 = u.json()
    asked = date.fromisoformat(v["created_at"][:10])
    due = rules.due_date(asked, date.fromisoformat(v["start_date"]))
    assert v2["job_card"] == "BH-05-002-014-001/245" and v2["card_held"] is False
    assert v2["due_date"] == due.isoformat() and v2["due_date_from_call"] is None and v2["status"] == "waiting"
    assert v2["due_provisional"] is True and v2["checkins_open"]["due"] == due.isoformat()
    assert [s["key"] for s in v2["steps"]][:3] == ["asked", "card_added", "due"]
    res = check(client, v2)
    assert res["result"] == "ok" and what(res).get("case") is True  # the receipt itself never changed
    # now the usual clocks: the stamp date moves the due date, as for any receipt
    stamp = asked + timedelta(days=2)
    v3 = client.put(f"/api/requests/{rid}/case", json={"stamped_on": stamp.isoformat()}).json()
    assert v3["due_date"] == rules.due_date(stamp, date.fromisoformat(v["start_date"])).isoformat()
    # a second number, or a number for an ordinary receipt, is refused; so is the letter for an ordinary receipt
    plain = make_receipt(client, caller="+91 90000 44003")
    assert client.put(f"/api/requests/{plain['id']}/card", json={"job_card": "BH-05-002-014-001/245"}).status_code == 400
    assert client.post(f"/api/requests/{plain['id']}/letters/card_return").status_code == 400


@pytest.mark.parametrize("lang", ["hi", "od", "te", "kn"])
def test_the_return_the_card_letter_in_every_language(tmp_path, lang):
    rec = {"id": "KKR-0042", "created_at": "2026-12-09T11:00:00+05:30", "lang": lang, "status": "incomplete",
           "names": [{"name": "सीता देवी", "rel": None}], "job_card": None, "village": "रामपुर", "state": "Bihar",
           "phone": "+91 90000 44002", "start_date": "2026-12-14", "days": 10, "due_date": None,
           "incomplete_reason": "card_held", "card_holder": "head"}
    out = letters.make_letter("card_return", rec, tmp_path, rules.DEFAULT_SETTINGS, today=TODAY)
    assert out["card_return"].endswith("KKR-0042-card-wapsi.pdf")
    assert (tmp_path / "KKR-0042-card-wapsi.pdf").read_bytes()[:4] == b"%PDF"
    t = letters.T[lang]["card_return"]
    assert "{holder}" in t["body"] and len(t["requests"]) == 4 and "1(4)" in t["law"][0] and "27" in t["law"][2]


def test_rules_for_a_card_added_later():
    rec = {"created_at": "2026-12-09T11:00:00+05:30", "start_date": "2026-12-14", "due_date": None,
           "status": "incomplete", "incomplete_reason": "card_held"}
    assert not rules.has_clock(rec) and rules.job_card_of(rec) is None
    rec["case"] = {"card_added": {"job_card": "BH-05-002-014-001/245", "on": "2026-12-20", "due_date": "2026-12-24"}}
    rec["status"] = "waiting"
    assert rules.has_clock(rec) and rules.job_card_of(rec) == "BH-05-002-014-001/245"
    assert rules.effective_due(rec) == date(2026, 12, 24)  # 9 Dec + 15 days: counted from the day the worker asked
