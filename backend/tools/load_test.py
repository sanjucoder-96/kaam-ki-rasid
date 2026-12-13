"""Virtual load test: many workers calling at once, against the real server, then a full integrity audit.

    cd backend && python tools/load_test.py [callers] [calls_per_caller]      # default 25 x 4 = 100 whole calls

What it does:
1. Starts the real app (uvicorn, one process, as `docker compose up` runs it) on a free local port, with a fresh
   temporary data folder and every API key removed: rules only, so the numbers measure this code, not a third party.
2. Runs `callers` virtual workers in parallel threads. Each makes `calls_per_caller` whole web calls through the HTTP
   API exactly as the browser does: consent -> details -> village -> read-back "yes" (receipt sealed, PDF made) ->
   "no" to sharing, then downloads its application PDF and checks it is a PDF.
3. Stops the server and audits the database it wrote: every call has exactly one receipt, receipt numbers are unique,
   every receipt's fields are what that worker said, and the whole record book (hash chain) verifies from line 1.

Prints latency per step (p50 / p95 / p99 / max), throughput, errors, and the audit. Exit code 0 only if there were
no errors and the audit passed.
"""
from __future__ import annotations

import json
import os
import socket
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from collections import defaultdict
from pathlib import Path

import httpx

BACKEND = Path(__file__).resolve().parents[1]
MONTHS = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]
TODAY = "2026-12-01"  # outside every sample farm pause, so every call has the same steps
START = (3, 12)       # 3 December: two days on
VILLAGE_A = ["राम", "श्याम", "सीता", "गोपाल", "मोहन", "लक्ष्मी", "शिव", "हरि", "गंगा", "चंदन"]
VILLAGE_B = ["पुर", "नगर", "गंज", "गढ़", "खेड़ा", "पाड़ा", "टोला", "डीह"]


def pct(xs: list[float], p: float) -> float:
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(p * (len(xs) - 1))))] if xs else 0.0


def free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def start_server(data: str, port: int) -> subprocess.Popen:
    env = {k: v for k, v in os.environ.items()
           if k not in ("SARVAM_API_KEY", "LLM_API_KEY", "TWILIO_AUTH_TOKEN", "TWILIO_ACCOUNT_SID", "HELPER_PIN")}
    env.update(DATA_DIR=data, DEMO_TODAY=TODAY, SEED_SAMPLE_DATA="false", LLM_PROVIDER="none")
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port",
                             str(port), "--log-level", "warning"], cwd=BACKEND, env=env)
    for _ in range(120):
        try:
            if httpx.get(f"http://127.0.0.1:{port}/api/health", timeout=1).status_code == 200:
                return proc
        except httpx.HTTPError:
            pass
        time.sleep(0.25)
    proc.kill()
    raise SystemExit("the server did not start")


def run(callers: int, per_caller: int) -> int:
    data = tempfile.mkdtemp(prefix="kkr-load-")
    port = free_port()
    base = f"http://127.0.0.1:{port}"
    server = start_server(data, port)
    lat: dict[str, list[float]] = defaultdict(list)
    errors: list[str] = []
    expected: dict[str, dict] = {}   # receipt id -> what that worker said
    lock = threading.Lock()

    def worker(w: int) -> None:
        with httpx.Client(base_url=base, timeout=60) as c:
            for k in range(per_caller):
                n = w * per_caller + k
                phone = f"+91 9{n:09d}"
                village = VILLAGE_A[n % 10] + VILLAGE_B[(n // 10) % 8]
                days = 5 + n % 20
                req = (f"मेरा नाम रमेश है, जॉब कार्ड बीएच 05 002 014 001 बटा {100 + n % 800}, "
                       f"{START[0]} {MONTHS[START[1] - 1]} से {days} दिन काम चाहिए")
                try:
                    t0 = time.perf_counter()
                    r = c.post("/api/calls", json={"lang": "hi", "caller_id": phone})
                    lat["start call"].append((time.perf_counter() - t0) * 1000)
                    r.raise_for_status()
                    cid = r.json()["call_id"]

                    def turn(step: str, text: str) -> dict:
                        t = time.perf_counter()
                        resp = c.post(f"/api/calls/{cid}/turn", json={"transcript": text})
                        lat[step].append((time.perf_counter() - t) * 1000)
                        resp.raise_for_status()
                        return resp.json()

                    turn("turn: consent", "हाँ")
                    r1 = turn("turn: details", req)
                    if r1.get("focus") != "village":
                        raise AssertionError(f"details: {r1.get('state')} {r1.get('focus')}")
                    if turn("turn: village", village)["state"] != "READBACK":
                        raise AssertionError("no read-back")
                    r2 = turn("turn: read-back yes (receipt sealed + PDF)", "हाँ")
                    rid = (r2.get("receipt") or {}).get("id")
                    if not rid:
                        raise AssertionError(f"no receipt: {r2.get('state')}")
                    turn("turn: share? no", "नहीं")
                    t = time.perf_counter()
                    pdf = c.get(r2["receipt"]["urls"]["application_pdf"])
                    lat["download application PDF"].append((time.perf_counter() - t) * 1000)
                    if pdf.status_code != 200 or pdf.content[:4] != b"%PDF":
                        raise AssertionError("bad PDF")
                    with lock:
                        expected[rid] = {"village": village, "days": days, "phone_digits": phone[-9:]}
                except Exception as e:  # noqa: BLE001 - every failure is counted and reported
                    with lock:
                        errors.append(f"worker {w} call {k}: {type(e).__name__}: {e}"[:200])

    t0 = time.perf_counter()
    threads = [threading.Thread(target=worker, args=(w,)) for w in range(callers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    wall = time.perf_counter() - t0
    server.terminate()
    server.wait(timeout=30)

    # ---- audit the database the server wrote
    sys.path.insert(0, str(BACKEND))
    os.environ["DATA_DIR"] = data
    from app import seal  # noqa: E402
    from app.store import Store  # noqa: E402
    st = Store(Path(data))
    recs = {r["id"]: r for r in st.list_requests()}
    mismatched = [rid for rid, exp in expected.items()
                  if rid not in recs or recs[rid].get("village") != exp["village"] or recs[rid].get("days") != exp["days"]
                  or exp["phone_digits"] not in "".join(ch for ch in str(recs[rid].get("phone")) if ch.isdigit())]
    chain = seal.check_chain(st.chain_all())

    total = callers * per_caller
    turns = sum(len(v) for k, v in lat.items() if k.startswith("turn"))
    print(f"\nVirtual load test: {callers} workers calling at once, {per_caller} whole calls each = {total} calls")
    print(f"one server process (uvicorn), rules only, {os.cpu_count()} CPU cores, Python {sys.version.split()[0]}\n")
    print(f"{'step':44s} {'n':>5s} {'p50 ms':>8s} {'p95 ms':>8s} {'p99 ms':>8s} {'max ms':>8s}")
    for k, v in lat.items():
        print(f"{k:44s} {len(v):5d} {statistics.median(v):8.1f} {pct(v, .95):8.1f} {pct(v, .99):8.1f} {max(v):8.1f}")
    print(f"\nwall time {wall:.1f} s | {total / wall * 60:.0f} whole calls per minute | {turns / wall:.1f} turns per second")
    print(f"errors: {len(errors)}")
    for e in errors[:10]:
        print("  ", e)
    ids = list(recs)
    print(f"receipts in the database: {len(recs)} (expected {len(expected)}), unique ids: {len(set(ids)) == len(ids)}")
    print(f"receipts whose village, days and phone match what that worker said: {len(expected) - len(mismatched)}"
          f" of {len(expected)}")
    print(f"record book: {chain['entries']} lines, verifies from line 1: {chain['ok']}")
    summary = {"calls": total, "callers": callers, "errors": len(errors), "receipts": len(recs),
               "fields_match": len(expected) - len(mismatched), "chain_ok": chain["ok"], "chain_lines": chain["entries"],
               "wall_s": round(wall, 1), "calls_per_min": round(total / wall * 60),
               "p50_ms": {k: round(statistics.median(v), 1) for k, v in lat.items()},
               "p95_ms": {k: round(pct(v, .95), 1) for k, v in lat.items()}}
    print("\nJSON " + json.dumps(summary, ensure_ascii=False))
    ok = not errors and not mismatched and chain["ok"] and len(recs) == len(expected) == total
    return 0 if ok else 1


if __name__ == "__main__":
    a = [int(x) for x in sys.argv[1:3]]
    sys.exit(run(*(a + [25, 4][len(a):])))
