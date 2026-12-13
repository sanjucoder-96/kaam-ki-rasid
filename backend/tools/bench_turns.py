"""Measure server-side latency of a whole web call with no keys (rules only), through the real HTTP API.

    cd backend && python tools/bench_turns.py [calls]

Uses a fresh temporary data folder and removes every API key from its own environment, so it never touches a real
database or a paid API. Prints p50 / p95 / max in milliseconds for: one call turn (speech already turned into text),
making the receipt (the read-back's "yes": save + seal + PDF), and downloading the application PDF. Network time,
speech-to-text and the voice are not included: they depend on the browser, Sarvam or Twilio, not on this code.
"""
from __future__ import annotations

import os
import statistics
import sys
import tempfile
import time
from datetime import date, timedelta
from pathlib import Path

for k in ("SARVAM_API_KEY", "LLM_API_KEY", "TWILIO_AUTH_TOKEN", "TWILIO_ACCOUNT_SID", "HELPER_PIN"):
    os.environ.pop(k, None)
os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="kkr-bench-")
os.environ["SEED_SAMPLE_DATA"] = "false"
os.environ["DEMO_TODAY"] = "2026-12-01"  # outside every sample farm pause, so each call has the same steps
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402

from app import main  # noqa: E402

MONTHS = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]


def pct(xs: list[float], p: float) -> float:
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(p * (len(xs) - 1))))]


def main_(n: int) -> None:
    turns, receipts, pdfs = [], [], []
    d = date(2026, 12, 1) + timedelta(days=2)
    req = (f"मेरा नाम रमेश है, जॉब कार्ड बीएच 05 002 014 001 बटा 245, {d.day} {MONTHS[d.month - 1]} से चौदह दिन "
           "काम चाहिए")
    with TestClient(main.app, client=("127.0.0.1", 50000)) as c:
        for i in range(n):
            cid = c.post("/api/calls", json={"lang": "hi", "caller_id": f"+91 90000 {10000 + i:05d}"}).json()["call_id"]

            def turn(text: str) -> dict:
                t0 = time.perf_counter()
                r = c.post(f"/api/calls/{cid}/turn", json={"transcript": text}).json()
                return r, (time.perf_counter() - t0) * 1000

            for text in ("हाँ", req, "रामपुर"):
                _, ms = turn(text)
                turns.append(ms)
            r, ms = turn("हाँ")  # the read-back's yes: the receipt is saved, sealed and its PDF made
            receipts.append(ms)
            if r.get("state") == "PAUSE_OFFER":
                r, _ = turn("हाँ")
            url = (r.get("receipt") or {}).get("urls", {}).get("application_pdf")
            if url:
                t0 = time.perf_counter()
                assert c.get(url).status_code == 200
                pdfs.append((time.perf_counter() - t0) * 1000)
    for name, xs in (("call turn (rules only)", turns), ("receipt made (save + seal + PDF)", receipts),
                     ("application PDF download", pdfs)):
        if xs:
            print(f"{name:34s} n={len(xs):4d}  p50={statistics.median(xs):7.1f} ms  p95={pct(xs, .95):7.1f} ms  "
                  f"max={max(xs):7.1f} ms")


if __name__ == "__main__":
    main_(int(sys.argv[1]) if len(sys.argv) > 1 else 30)
