"""v1.6.1: a letter to the Ombudsperson never says "no work by" a date that is still to come.

Found in the worker-scenario walkthrough: for an application the panchayat refused before its due date, the 1.6.0
letter, dated 10 December, said "we got no work by 25 December" and asked for the allowance. Before the due date the
letter is now a complaint about the refusal only (Sch. II 2(1), 2(3), Sec. 11(1), Sec. 27, Grievance Rules 4(4)-(5));
once the due date has passed (or on it, after a "no work" answer) it is the complaint about late work and the
allowance, as before. And after a demo check-in call that jumped ahead to its deadline, a letter drafted from the
dashboard is dated as of that call's day, so it never quotes a refusal or complaint dated after the letter itself."""
import string
from datetime import date, timedelta

import pypdfium2 as pdfium
import pytest

from app import config, letters, main, rules
from test_seal import client, make_receipt  # noqa: F401 - client is a fixture

S = rules.DEFAULT_SETTINGS
VERIFY = {"url": "https://example.org/v/KKR-0097?h=00&n=1", "base": "https://example.org",
          "code": "0123 4567 89AB CDEF", "line": 1}


def receipt(lang="hi", status="waiting", refused="2026-12-10", filed=None) -> dict:
    case = {}
    if refused:
        case["refused"] = {"on": refused, "via": "helper"}
    if filed:
        case["grievance"] = {"filed_on": filed, "reg_no": "BR/26/7"}
    return {"id": "KKR-0097", "created_at": "2026-12-10T11:05:00+05:30", "phone": "+91 98765 43210", "lang": lang,
            "status": status, "names": [{"name": "Sunita Devi", "rel": None}], "job_card": "BH-05-002-014-001/245",
            "village": "Rampur", "state": "Bihar", "start_date": "2026-12-11", "days": 14, "due_date": "2026-12-25",
            "case": case}


def pdf_text(src) -> str:
    pdf = pdfium.PdfDocument(src)
    try:
        return "".join(pdf[i].get_textpage().get_text_range() for i in range(len(pdf)))
    finally:
        pdf.close()


def turn(c, cid, text):
    return c.post(f"/api/calls/{cid}/turn", json={"transcript": text}).json()


@pytest.fixture
def spy(monkeypatch):
    """What date each letter is drafted as of."""
    seen = []
    real = letters.make_letter

    def make_letter(kind, rec, out_dir, settings, **kw):
        seen.append((kind, kw.get("today"), kw.get("demo_date")))
        return real(kind, rec, out_dir, settings, **kw)
    monkeypatch.setattr(main.letters, "make_letter", make_letter)
    return seen


# ---------------------------------------------------------------- the rule
def test_work_is_late_only_after_the_due_date_or_on_it_after_a_no():
    r = receipt()
    assert not rules.work_late(r, date(2026, 12, 10))
    assert not rules.work_late(r, date(2026, 12, 25))   # the due date itself, before anyone said "no work"
    assert rules.work_late(r, date(2026, 12, 26))
    assert rules.work_late({**r, "status": "overdue"}, date(2026, 12, 25))  # "no work" on the due date's call
    assert not rules.work_late({**r, "status": "overdue"}, date(2026, 12, 20))  # never before the due date
    assert not rules.work_late({**r, "due_date": None}, date(2027, 1, 1))


# ---------------------------------------------------------------- the letter, in four languages
@pytest.mark.parametrize("lang", ["hi", "od", "te", "kn"])
def test_before_the_due_date_the_letter_is_about_the_refusal_only(tmp_path, lang):
    r = receipt(lang)
    early = pdf_text(letters.make_letter("ombudsperson", r, tmp_path / "a", S, verify=VERIFY,
                                         today=date(2026, 12, 10))["ombudsperson"])
    assert "2(3)" in early and "11(1)" in early and "4(5)" in early and "27" in early and "29" in early
    assert "11(2)" not in early and "11(5)" not in early  # nothing about the allowance yet
    late = pdf_text(letters.make_letter("ombudsperson", r, tmp_path / "b", S, verify=VERIFY,
                                        today=date(2026, 12, 26))["ombudsperson"])
    assert "11(2)" in late and "11(5)" in late and "2(3)" not in late
    k = letters.T[lang]["ombudsperson"]
    assert "{due}" in k["body"] and "{due}" not in k["early"]["body"]  # the "no work by <due date>" sentence
    assert not any("11(2)" in line for line in k["early"]["law"])


def test_the_early_letter_has_the_same_parts_and_slots_in_every_language():
    def slots(s):
        return {f for _, f, _, _ in string.Formatter().parse(s) if f}
    hi = letters.T["hi"]["ombudsperson"]["early"]
    for lang in ("od", "te", "kn"):
        e = letters.T[lang]["ombudsperson"]["early"]
        assert e.keys() == hi.keys(), lang
        for key in ("title", "subject", "body"):
            assert slots(e[key]) == slots(hi[key]), (lang, key)
        assert (len(e["requests"]), len(e["law"])) == (len(hi["requests"]), len(hi["law"])), lang
        assert all(not slots(x) for x in e["requests"] + e["law"]), lang


def test_a_complaint_alone_before_the_due_date_gets_no_letter(tmp_path):
    r = receipt(refused=None, filed="2026-12-12")
    with pytest.raises(ValueError):
        letters.make_letter("ombudsperson", r, tmp_path, S, today=date(2026, 12, 12))
    # after the due date the same receipt gets the complaint about late work, with the complaint's number
    text = pdf_text(letters.make_letter("ombudsperson", r, tmp_path, S, verify=VERIFY,
                                        today=date(2026, 12, 26))["ombudsperson"])
    assert "11(2)" in text and "BR/26/7" in text


# ---------------------------------------------------------------- over HTTP
def test_the_walkthrough_case_over_http(client, monkeypatch, spy):
    """DEMO_TODAY=2026-12-10, a refusal entered on the dashboard the same day, then the Ombudsperson letter."""
    monkeypatch.setattr(config, "DEMO_TODAY", "2026-12-10")
    r = make_receipt(client, caller="+91 90000 32101")
    rid, due = r["id"], date.fromisoformat(r["due_date"])
    assert due > date(2026, 12, 10)
    assert client.post(f"/api/requests/{rid}/letters/ombudsperson").status_code == 400  # nothing late or refused
    assert client.put(f"/api/requests/{rid}/case", json={"refused_on": "2026-12-10"}).status_code == 200
    o = client.post(f"/api/requests/{rid}/letters/ombudsperson")
    assert o.status_code == 200 and spy[-1] == ("ombudsperson", date(2026, 12, 10), None)
    text = pdf_text(client.get(o.json()["urls"]["letters"]["ombudsperson"]).content)
    assert "2(3)" in text and "11(2)" not in text
    # the day after the due date, the same receipt's letter is about late work and the allowance
    monkeypatch.setattr(config, "DEMO_TODAY", (due + timedelta(days=1)).isoformat())
    o = client.post(f"/api/requests/{rid}/letters/ombudsperson")
    assert o.status_code == 200 and spy[-1] == ("ombudsperson", due + timedelta(days=1), None)
    text = pdf_text(client.get(o.json()["urls"]["letters"]["ombudsperson"]).content)
    assert "11(2)" in text and "2(3)" not in text


def test_a_complaint_alone_before_the_due_date_is_refused_with_a_reason(client, monkeypatch):
    monkeypatch.setattr(config, "DEMO_TODAY", "2026-12-10")
    rid = make_receipt(client, caller="+91 90000 32103")["id"]
    assert client.put(f"/api/requests/{rid}/case", json={"grievance_filed_on": "2026-12-10"}).status_code == 200
    o = client.post(f"/api/requests/{rid}/letters/ombudsperson")
    assert o.status_code == 400 and "refused" in o.json()["detail"]


def test_after_a_demo_refusal_the_dashboard_letters_are_dated_as_of_that_call(client, monkeypatch, spy):
    """The stage beat: "📞 5 days before" (demo), "पंचायत ने आवेदन नहीं लिया", "हाँ", then the dashboard buttons."""
    monkeypatch.setattr(config, "DEMO_TODAY", "2026-12-13")
    r = make_receipt(client, caller="+91 90000 32102")
    rid = r["id"]
    s = client.post("/api/calls", json={"kind": "checkin", "request_id": rid, "which": "before", "jump": True}).json()
    day = date.fromisoformat(s["demo_date"])
    assert day > date(2026, 12, 13)
    assert turn(client, s["call_id"], "पंचायत ने आवेदन नहीं लिया")["state"] == "REFUSAL_OFFER"
    assert turn(client, s["call_id"], "हाँ")["ended"]
    assert spy[-1] == ("refusal", day, day)  # drafted in the call, as of its day
    rec = client.get(f"/api/requests/{rid}").json()
    assert rec["case"]["refused"] == {"on": day.isoformat(), "via": "voice", "demo_on": day.isoformat()}
    o = client.post(f"/api/requests/{rid}/letters/ombudsperson")
    assert o.status_code == 200 and spy[-1] == ("ombudsperson", day, day)
    text = pdf_text(client.get(o.json()["urls"]["letters"]["ombudsperson"]).content)
    assert "2(3)" in text and "11(2)" not in text  # still before the due date on that day
    assert client.post(f"/api/requests/{rid}/letters/refusal").status_code == 200
    assert spy[-1] == ("refusal", day, day)
    assert client.get(f"/api/requests/{rid}").json()["case"]["refusal"]["drafted_on"] == day.isoformat()


def test_after_a_demo_due_date_call_the_dashboard_letter_is_about_late_work(client, monkeypatch, spy):
    monkeypatch.setattr(config, "DEMO_TODAY", "2026-12-13")
    rid = make_receipt(client, caller="+91 90000 32104")["id"]
    s = client.post("/api/calls", json={"kind": "checkin", "request_id": rid, "which": "due", "jump": True}).json()
    due = date.fromisoformat(s["demo_date"])
    turn(client, s["call_id"], "नहीं")
    assert turn(client, s["call_id"], "हाँ")["ended"]  # the allowance application and the complaint
    rec = client.get(f"/api/requests/{rid}").json()
    assert rec["status"] == "overdue" and rec["case"]["grievance"]["filed_on"] == due.isoformat()
    o = client.post(f"/api/requests/{rid}/letters/ombudsperson")
    assert o.status_code == 200 and spy[-1] == ("ombudsperson", due, due)
    text = pdf_text(client.get(o.json()["urls"]["letters"]["ombudsperson"]).content)
    assert "11(2)" in text and "2(3)" not in text


def test_no_demo_no_change_and_no_letter_to_the_ombudsperson_once_work_was_given(client, monkeypatch, spy):
    monkeypatch.setattr(config, "DEMO_TODAY", "2026-12-13")
    rid = make_receipt(client, caller="+91 90000 32105")["id"]
    assert main._letter_as_of(client.get(f"/api/requests/{rid}").json()) is None
    assert client.put(f"/api/requests/{rid}/case", json={"refused_on": "2026-12-13"}).status_code == 200
    assert client.post(f"/api/requests/{rid}/letters/refusal").status_code == 200
    assert spy[-1] == ("refusal", date(2026, 12, 13), None)  # a real (not demo) date, no demo line
    cid = client.post("/api/calls", json={"kind": "checkin", "request_id": rid, "which": "before"}).json()["call_id"]
    turn(client, cid, "हाँ")
    turn(client, cid, "दस दिन")
    assert client.get(f"/api/requests/{rid}").json()["status"] == "work_given"
    o = client.post(f"/api/requests/{rid}/letters/ombudsperson")
    assert o.status_code == 400 and "Work was given" in o.json()["detail"]
