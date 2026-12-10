"""v1.6.0 item 6: a caller who already has a receipt is greeted by name, after a name check, and hears the status
only. Someone else on the same phone hears nothing about the receipt. Settings switch it for the phone line (the
default), the call screen too (a demo), or off. Also: a worker who keeps a start date inside the farm pause still
leaves with a dated receipt."""
from datetime import date, timedelta

import pytest

from app import main, rules
from app.dialogue import Call
from test_clocks import at, due_of
from test_dialogue import REQUEST, FakeStore, made_receipt, new_call
from test_seal import client, make_receipt  # noqa: F401 - client is a fixture


@pytest.fixture
def store():
    return FakeStore()


def returning_call(store, rid="KKR-0001", lang="hi"):
    c = Call(store.services(), caller_id="+91 90000 00001", returning=rid, lang=lang)
    return c, c.start()


def test_the_name_is_checked_before_anything_is_said(store):
    made_receipt(store)
    c, r = returning_call(store)
    name = store.reqs["KKR-0001"]["names"][0]["name"]
    assert r["state"] == "RETURNING" and name in r["agent"][0]["text"]
    assert "KKR-0001" not in r["agent"][0]["text"]  # no receipt, date or status before the yes
    r = c.turn("हाँ")
    keys = [m["key"] for m in r["agent"]]
    assert keys == ["returning_waiting", "returning_new"] and r["state"] == "RETURNING_NEW"
    assert "KKR-0001" in r["agent"][0]["en"]
    for private in ("BH-05", "रामपुर", "Rampur"):
        assert private not in r["agent"][0]["text"]  # status only: no job card, no village
    r = c.turn("हाँ")  # this yes is the consent: the request question comes next, the recording starts
    assert r["state"] == "REQUEST" and c.consent and r.get("start_recording")


def test_someone_else_on_the_phone_hears_nothing_about_the_receipt(store):
    made_receipt(store)
    c, r = returning_call(store)
    r = c.turn("नहीं")
    assert r["state"] == "CONSENT" and [m["key"] for m in r["agent"]] == ["consent_again"]
    assert not any("KKR-0001" in m["text"] for m in r["agent"])
    r = c.turn("हाँ")
    assert r["state"] == "REQUEST"


def test_no_new_request_ends_and_keeps_nothing(store):
    made_receipt(store)
    c, r = returning_call(store)
    c.turn("हाँ")
    r = c.turn("नहीं")
    assert r["ended"] and r.get("deleted") and [m["key"] for m in r["agent"]] == ["returning_bye"]
    assert len(store.reqs) == 1


def test_two_unclear_answers_at_the_name_check_start_fresh(store):
    made_receipt(store)
    c, r = returning_call(store)
    c.turn("समझ नहीं आया")
    r = c.turn("पता नहीं")
    assert r["state"] == "CONSENT" and not any("KKR-0001" in m["text"] for m in r["agent"])


@pytest.mark.parametrize("lang", ["od", "te", "kn"])
def test_every_language_greets_and_tells_the_status(store, lang):
    made_receipt(store)
    c, r = returning_call(store, lang=lang)
    assert r["agent"][0]["lang"] == lang and r["state"] == "RETURNING"


def test_the_status_follows_the_receipt(store):
    made_receipt(store)
    rec = store.reqs["KKR-0001"]
    c, _ = returning_call(store)
    assert c._returning_status(rec)["key"] == "returning_waiting"
    at(store, due_of(store) + timedelta(days=1))
    assert c._returning_status(rec)["key"] == "returning_late"
    rec["case"] = {"grievance": {"filed_on": due_of(store).isoformat()}}
    assert c._returning_status(rec)["key"] == "returning_complaint"
    rec["status"] = "work_given"
    assert c._returning_status(rec)["key"] == "returning_work"
    assert c._returning_status(dict(rec, status="incomplete"))["key"] == "returning_incomplete"


def test_the_switch_and_the_number_match(client, monkeypatch):
    r = make_receipt(client, caller="+91 90000 34001")
    settings = dict(rules.DEFAULT_SETTINGS)
    assert main._returning_receipt("+91 90000 34001", "phone", settings) == r["id"]
    assert main._returning_receipt("09000034001", "phone", settings) == r["id"]   # same last ten digits
    assert main._returning_receipt("+91 90000 34001", "web", settings) is None     # default: phone line only
    assert main._returning_receipt("+91 90000 34001", "web", dict(settings, greet_returning="all")) == r["id"]
    assert main._returning_receipt("+91 90000 34001", "phone", dict(settings, greet_returning="off")) is None
    assert main._returning_receipt("+91 90000 34999", "phone", settings) is None
    assert main._returning_receipt("", "phone", settings) is None
    with pytest.raises(main.HTTPException):
        main.clean_settings({"greet_returning": "yes"})

    client.put("/api/settings", json={"greet_returning": "all"})
    try:
        out = client.post("/api/calls", json={"kind": "request", "lang": "hi", "caller_id": "+91 90000 34001"}).json()
        assert out["state"] == "RETURNING"
        out = client.post("/api/calls", json={"kind": "request", "lang": "hi", "caller_id": "+91 90000 34002"}).json()
        assert out["state"] == "CONSENT"
    finally:
        client.put("/api/settings", json={"greet_returning": "phone"})


# ---------------------------------------------------------------- the farm pause (the coordinator's walkthrough)
def pause_call(store):
    """Bihar's sample pause runs 15 Dec to 5 Jan: ask for 20 December."""
    c, _ = new_call(store)
    c.turn("हाँ")
    c.turn("मेरा नाम रमेश, जॉब कार्ड BH 05 002 014 001 बटा 245, गाँव रामपुर, 20 दिसंबर से 14 दिन काम चाहिए")
    return c


def test_a_worker_who_keeps_a_date_in_the_pause_still_gets_a_receipt(store):
    c = pause_call(store)
    r = c.turn("हाँ")  # the read-back is right
    assert r["state"] == "PAUSE_OFFER"
    r = c.turn("नहीं")
    assert r["state"] == "ASK" and c.pending == "start_date"
    assert c.turn("22 दिसंबर")["state"] == "FIELD_CONFIRM"  # another date inside the same pause
    assert c.turn("हाँ")["state"] == "ANYTHING_ELSE"
    r = c.turn("नहीं")
    assert r.get("receipt") and [m["key"] for m in r["agent"]][0] == "farm_pause_kept"  # no second offer
    rec = store.reqs[r["receipt"]["id"]]
    assert rec["start_date"].endswith("-12-22") and rec["farm_pause"]["end"].endswith("-01-05")
    resume = date.fromisoformat(rec["farm_pause"]["end"]) + timedelta(days=1)
    made = date.fromisoformat(rec["created_at"][:10])
    assert rec["due_date"] == rules.due_date(made, resume).isoformat()
    assert rules.effective_due(rec) == date.fromisoformat(rec["due_date"])


def test_a_date_outside_the_pause_after_a_no_is_an_ordinary_receipt(store):
    c = pause_call(store)
    c.turn("हाँ")
    c.turn("नहीं")
    c.turn("10 दिसंबर")
    c.turn("हाँ")
    r = c.turn("नहीं")
    rec = store.reqs[r["receipt"]["id"]]
    assert rec["start_date"].endswith("-12-10") and "farm_pause" not in rec
    assert "farm_pause_kept" not in [m["key"] for m in r["agent"]]
