"""v1.6.0 item 5: the panchayat's stamp date, a refusal, or neither, for each application.

Sec. 11(1): the 15 days run from the day the application is received. Until a helper enters the date on the dated
receipt, the due date counted from the call is provisional; once entered, the due date and every later clock count
from it. Each change is a sealed line in the record book, and the receipt itself never changes."""
from datetime import date, timedelta

from app import main, rules
from test_clocks import at, checkin, due_of
from test_dialogue import FakeStore, made_receipt
from test_seal import check, client, make_receipt, what  # noqa: F401 - client is a fixture


def test_the_due_date_counts_from_the_stamp_once_entered():
    rec = {"created_at": "2026-12-13T11:00:00+05:30", "start_date": "2026-12-14", "due_date": "2026-12-28"}
    assert rules.effective_due(rec) == date(2026, 12, 29) and rules.stamped_on(rec) is None
    rec["case"] = {"application": {"stamped_on": "2026-12-17"}}
    assert rules.effective_due(rec) == date(2027, 1, 1)  # 17 Dec + 15 days
    rec["start_date"] = "2027-01-10"                       # a later start date still wins
    assert rules.effective_due(rec) == date(2027, 1, 25)


def test_advance_request_and_delayed_acknowledgment_across_year():
    rec = {"created_at": "2026-12-20T12:00:00+05:30", "start_date": "2027-01-15",
           "due_date": "2027-01-15", "status": "waiting"}
    assert rules.effective_due(rec) == date(2027, 1, 30)
    rec["case"] = {"application": {"stamped_on": "2026-12-24"}}
    assert rules.effective_due(rec) == date(2027, 1, 30)
    assert rules.checkin_date(rec, "before", {}) == date(2027, 1, 25)
    rec["case"]["application"]["stamped_on"] = "2027-01-16"
    assert rules.effective_due(rec) == date(2027, 1, 31)
    assert rules.due_date(date(2026, 12, 24), date(2026, 12, 24)) == date(2027, 1, 8)
    assert rec["due_date"] == "2027-01-15"


def test_stamp_and_refusal_over_http(client):
    r = make_receipt(client, caller="+91 90000 33001")
    rid = r["id"]
    original_pdf = client.get(r["urls"]["application_pdf"]).content
    assert r["due_provisional"] is True and r["due_date"] == r["due_date_from_call"]
    made = date.fromisoformat(r["created_at"][:10])
    stamp = made + timedelta(days=3)
    u = client.put(f"/api/requests/{rid}/case", json={"stamped_on": stamp.isoformat()})
    assert u.status_code == 200
    v = u.json()
    start = date.fromisoformat(v["start_date"])
    assert v["due_date"] == rules.due_date(stamp, start).isoformat() and v["due_provisional"] is False
    assert v["due_date_from_call"] == r["due_date"] and v["case"]["application"] == {"stamped_on": stamp.isoformat()}
    assert [s["key"] for s in v["steps"]][:3] == ["asked", "stamped", "due"]
    assert v["checkins_open"]["due"] == v["due_date"]
    assert v["application_received_on"] == stamp.isoformat()
    assert v["case"]["allocation_deadline"]["date"] == v["due_date"]
    assert client.get(v["urls"]["application_pdf"]).content == original_pdf
    res = check(client, v)
    assert res["result"] == "ok" and what(res).get("case") is True  # a sealed line; the receipt is unchanged

    # cleared again: back to the date from the call
    v = client.put(f"/api/requests/{rid}/case", json={"stamped_on": None}).json()
    assert v["due_date"] == r["due_date"] and v["due_provisional"] is True and "application" not in v["case"]

    # the helper records a refusal: the refusal letter and the block-office application can now be drafted
    v = client.put(f"/api/requests/{rid}/case", json={"refused_on": made.isoformat()}).json()
    assert v["case"]["refused"] == {"on": made.isoformat(), "via": "helper"}
    assert {"key": "refused", "state": "late"}.items() <= v["steps"][1].items()
    d = client.post(f"/api/requests/{rid}/letters/refusal")
    assert d.status_code == 200 and d.json()["urls"]["po_application_pdf"]
    assert client.get(d.json()["urls"]["letters"]["refusal"]).content[:4] == b"%PDF"
    assert check(client, d.json())["result"] == "ok"

    for bad in ({"stamped_on": "2026-13-01"}, {"stamped_on": (made - timedelta(days=1)).isoformat()},
                {"refused_on": "yesterday"}):
        assert client.put(f"/api/requests/{rid}/case", json=bad).status_code == 400


def test_the_due_date_call_follows_the_stamp_date():
    store = FakeStore()
    made_receipt(store)
    rec = store.reqs["KKR-0001"]
    old_due = due_of(store)
    stamp = date.fromisoformat(rec["created_at"][:10]) + timedelta(days=5)
    rec["case"] = {"application": {"stamped_on": stamp.isoformat()}}
    at(store, old_due)  # the old due date: the stamp date gives five more days, so a "no" is only noted
    _, r = checkin(store, "due", "नहीं")
    assert r["ended"] and rec["status"] == "waiting" and r["agent"][0]["key"] == "checkin_no_early"
    at(store, rules.effective_due(rec))
    _, r = checkin(store, "due", "नहीं")
    assert r["state"] == "GRIEVANCE_OFFER" and rec["status"] == "overdue"


def test_case_steps_show_a_refusal_as_missed():
    rec = {"created_at": "2026-12-13T11:00:00+05:30", "start_date": "2026-12-14", "due_date": "2026-12-28",
           "status": "waiting", "case": {"refused": {"on": "2026-12-15", "via": "voice"}}}
    steps = rules.case_steps(rec, rules.DEFAULT_SETTINGS, date(2026, 12, 16))
    assert [(s["key"], s["state"]) for s in steps][:2] == [("asked", "done"), ("refused", "late")]
    assert main.HTTPException  # the module loads with the new fields
