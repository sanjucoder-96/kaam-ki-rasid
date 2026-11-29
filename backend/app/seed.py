"""Three labelled SAMPLE requests so the dashboard shows every status on first run."""
from __future__ import annotations

from datetime import datetime, timedelta

from . import rules


def sample_records(now: datetime) -> list[dict]:
    today = now.date()

    def rec(rid, names, village, jc, created_days_ago, start_offset, days, status, extra=None):
        created = now - timedelta(days=created_days_ago, hours=2)
        start = today + timedelta(days=start_offset)
        r = {
            "id": rid, "sample": True, "created_at": created.isoformat(timespec="seconds"),
            "phone": "+91 90000 0099" + rid[-1], "lang": "hi", "status": status, "names": names,
            "job_card": jc, "job_card_photo": None, "village": village, "state": rules.state_from_job_card(jc),
            "start_date": start.isoformat(), "days": days,
            "due_date": rules.due_date(created.date(), start).isoformat(),
            "shared_with_union": True, "callback_requested": False, "extractor": "rules",
            "transcript": [{"t": created.isoformat(timespec="seconds"), "who": "agent",
                            "text": "(sample record — no real call)"}],
            "checkins": [],
        }
        r.update(extra or {})
        return r

    return [
        rec("KKR-9001", [{"name": "सीता देवी", "rel": None}], "सोनपुर", "BH-05-002-011-004/88", 25, -10, 20,
            "work_given", {"days_worked": 12, "checkins": [
                {"t": (now - timedelta(days=11)).isoformat(timespec="seconds"), "which": "before", "answer": "yes",
                 "days": 12}]}),
        rec("KKR-9002", [{"name": "मोहन", "rel": None}, {"name": "गीता", "rel": "पत्नी"}], "रामपुर",
            "BH-05-002-014-001/245", 4, 3, 14, "waiting"),
        rec("KKR-9003", [{"name": "राजू मांझी", "rel": None}], "बेलागंज", "JH-03-005-012-001/31", 20, -12, 10,
            "waiting", {"checkins": [
                {"t": (now - timedelta(days=10)).isoformat(timespec="seconds"), "which": "before", "answer": "no"}]}),
    ]
