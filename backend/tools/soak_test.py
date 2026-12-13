"""Progressive and sustained load test against the real server, with an audit and a machine-readable JSON report.

    cd backend && python tools/soak_test.py                       # ladder 10,50,100,250,500 x 60 s, then 1,000 x 600 s
    python tools/soak_test.py --stages 10:30,100:60 --workers 3 --redis redis://127.0.0.1:6379/0 \\
        --database-url postgresql://... --report /tmp/soak.json

What one "session" is (and is not): a simulated caller, i.e. an HTTP client that runs complete web conversations
through the same API the call screen uses (start call -> consent -> details -> village -> read-back yes, which seals
the receipt -> share? no), with think time between turns, one call after another, for the whole stage. It is NOT a
phone (PSTN) call, it sends no audio, and it uses no speech or AI provider (the server runs rules-only): the numbers
measure this code and its database, not Twilio, Sarvam or an LLM.

Per stage it reports completed / failed calls (a call counts as completed only if every step answered as expected
and its receipt matched what the caller said; a retry that ended in an error is a failure), p50/p95/p99/max latency
per step and over all turns, throughput, HTTP errors and retries, and the server's CPU and memory (every uvicorn
process, read from /proc) and the load generator's own CPU. After the last stage it audits the database: one receipt
per completed call, every receipt's fields as said, unique receipt numbers, and the whole record book (hash chain)
verifying from line 1; a sample of application PDFs is downloaded and opened.

Exit code 0 only if every assertion passed (see --min-completion, --max-error-rate, --max-p95).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import platform
import random
import socket
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from collections import Counter, defaultdict
from pathlib import Path

import httpx

BACKEND = Path(__file__).resolve().parents[1]
MONTHS = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]
TODAY = "2026-12-01"   # outside every sample farm pause, so every call has the same steps
START = (3, 12)        # "3 दिसंबर": two days on
VILLAGE_A = ["राम", "श्याम", "सीता", "गोपाल", "मोहन", "लक्ष्मी", "शिव", "हरि", "गंगा", "चंदन"]
VILLAGE_B = ["पुर", "नगर", "गंज", "गढ़", "खेड़ा", "पाड़ा", "टोला", "डीह"]
TICK = os.sysconf("SC_CLK_TCK") if hasattr(os, "sysconf") else 100


def pct(xs: list[float], p: float) -> float:
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(p * (len(xs) - 1))))] if xs else 0.0


def summary(xs: list[float]) -> dict:
    if not xs:
        return {"n": 0}
    return {"n": len(xs), "p50_ms": round(pct(xs, .5), 1), "p95_ms": round(pct(xs, .95), 1),
            "p99_ms": round(pct(xs, .99), 1), "max_ms": round(max(xs), 1)}


def free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


# ------------------------------------------------------------------ the server under test
def start_server(args, data: str, port: int) -> subprocess.Popen:
    env = {k: v for k, v in os.environ.items()
           if k not in ("SARVAM_API_KEY", "LLM_API_KEY", "TWILIO_AUTH_TOKEN", "TWILIO_ACCOUNT_SID", "HELPER_PIN",
                        "DATABASE_URL", "REDIS_URL", "CALL_STATE")}
    env.update(DATA_DIR=data, DEMO_TODAY=TODAY, SEED_SAMPLE_DATA="false", LLM_PROVIDER="none",
               PDF_MODE=args.pdf_mode, MAX_LIVE_CALLS=str(max(5000, args.max_sessions * 4)))
    if args.redis:
        env.update(REDIS_URL=args.redis, CALL_STATE="redis")
    if args.database_url:
        env["DATABASE_URL"] = args.database_url
    cmd = [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port),
           "--log-level", "warning", "--no-access-log", "--backlog", "4096", "--timeout-keep-alive", "30"]
    if args.workers > 1:
        cmd += ["--workers", str(args.workers)]
    proc = subprocess.Popen(cmd, cwd=BACKEND, env=env)
    for _ in range(240):
        try:
            if httpx.get(f"http://127.0.0.1:{port}/api/health", timeout=1).status_code == 200:
                return proc
        except httpx.HTTPError:
            pass
        time.sleep(0.25)
    proc.kill()
    raise SystemExit("the server did not start")


def _children(pid: int) -> list[int]:
    out = []
    for d in Path("/proc").iterdir():
        if d.name.isdigit():
            try:
                fields = (d / "stat").read_text().rsplit(")", 1)[1].split()
                if int(fields[1]) == pid:
                    out.append(int(d.name))
            except (OSError, IndexError, ValueError):
                pass
    return out


def _cpu_ticks(pid: int) -> int:
    try:
        f = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
        return int(f[11]) + int(f[12])
    except (OSError, IndexError, ValueError):
        return 0


def _rss_mb(pid: int) -> float:
    try:
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) / 1024
    except (OSError, ValueError):
        pass
    return 0.0


class Sampler(threading.Thread):
    """Once a second: CPU (100% = one core) and resident memory of every server process, and this process's CPU."""

    def __init__(self, server_pid: int):
        super().__init__(daemon=True)
        self.pid, self.samples, self.running, self.mark = server_pid, [], True, "setup"

    def run(self) -> None:
        last = None
        while self.running:
            pids = [self.pid] + _children(self.pid)
            now = time.monotonic()
            ticks = sum(_cpu_ticks(p) for p in pids)
            # the load generator: this process and its client processes (--procs), not the server
            me = _cpu_ticks(os.getpid()) + sum(_cpu_ticks(p) for p in _children(os.getpid()) if p != self.pid)
            rss = sum(_rss_mb(p) for p in pids)
            if last:
                dt = now - last[0]
                self.samples.append({"stage": self.mark, "server_cpu_pct": (ticks - last[1]) / TICK / dt * 100,
                                     "loadgen_cpu_pct": (me - last[2]) / TICK / dt * 100, "server_rss_mb": rss,
                                     "processes": len(pids)})
            last = (now, ticks, me)
            time.sleep(1.0)

    def stage(self, name: str) -> dict:
        xs = [s for s in self.samples if s["stage"] == name]
        if not xs:
            return {}
        cpu = [s["server_cpu_pct"] for s in xs]
        return {"server_cpu_pct_avg": round(sum(cpu) / len(cpu), 1), "server_cpu_pct_max": round(max(cpu), 1),
                "server_rss_mb_max": round(max(s["server_rss_mb"] for s in xs), 1),
                "loadgen_cpu_pct_avg": round(sum(s["loadgen_cpu_pct"] for s in xs) / len(xs), 1),
                "server_processes": max(s["processes"] for s in xs), "samples": len(xs)}


class Probe(threading.Thread):
    """A canary caller in this lightly loaded process: whole calls back to back, one second apart, timing each request.
    When the load generator itself is busy, its own latencies include its queueing; the probe's do not, so the two
    together tell the server's latency apart from the generator's."""

    def __init__(self, base: str):
        super().__init__(daemon=True)
        self.base, self.running, self.mark = base, True, "setup"
        self.lat: dict[str, list[float]] = defaultdict(list)
        self.calls: Counter = Counter()

    def run(self) -> None:
        n = 990_000_000
        with httpx.Client(base_url=self.base, timeout=30) as c:
            while self.running:
                n += 1
                mark = self.mark
                try:
                    t = time.perf_counter()
                    cid = c.post("/api/calls", json={"lang": "hi", "caller_id": f"+91 9{n}"}).json()["call_id"]
                    self.lat[mark].append((time.perf_counter() - t) * 1000)
                    req = (f"मेरा नाम रमेश है, जॉब कार्ड बीएच 05 002 014 001 बटा 999, "
                           f"{START[0]} {MONTHS[START[1] - 1]} से 9 दिन काम चाहिए")
                    for text in ("हाँ", req, "रामपुर", "हाँ", "नहीं"):
                        t = time.perf_counter()
                        r = c.post(f"/api/calls/{cid}/turn", json={"transcript": text})
                        self.lat[mark].append((time.perf_counter() - t) * 1000)
                        r.raise_for_status()
                    self.calls[(mark, "ok" if r.json().get("ended") else "unexpected")] += 1
                except Exception:  # noqa: BLE001 - counted, the probe carries on
                    self.calls[(mark, "error")] += 1
                time.sleep(1.0)

    def stage(self, name: str) -> dict:
        return {"latency": summary(self.lat.get(name, [])), "calls_ok": self.calls[(name, "ok")],
                "calls_not_ok": self.calls[(name, "unexpected")] + self.calls[(name, "error")]}


# ------------------------------------------------------------------ one simulated caller
class Stage:
    def __init__(self, name: str, sessions: int):
        self.name, self.sessions = name, sessions
        self.lat: dict[str, list[float]] = defaultdict(list)
        self.started = self.completed = self.retries = 0
        self.failures: Counter = Counter()
        self.http_errors: Counter = Counter()
        self.expected: dict[str, dict] = {}       # call id -> what the caller said (completed calls only)
        self.pdfs_checked = self.pdfs_ok = 0
        self.t0 = self.t1 = 0.0


class Failed(Exception):
    pass


async def post(client: httpx.AsyncClient, st: Stage, step: str, path: str, body: dict, retries: int) -> dict:
    """POST with an Idempotency-Key; retried with backoff and jitter after a network error or a 503 (busy)."""
    key = uuid.uuid4().hex
    for attempt in range(retries + 1):
        t = time.perf_counter()
        try:
            r = await client.post(path, json=body, headers={"Idempotency-Key": key})
        except httpx.HTTPError as e:
            st.http_errors[type(e).__name__] += 1
            if attempt == retries:
                raise Failed(f"{step}: {type(e).__name__}")
            st.retries += 1
            await asyncio.sleep(min(4.0, 0.5 * 2 ** attempt) * random.uniform(0.5, 1.5))
            continue
        st.lat[step].append((time.perf_counter() - t) * 1000)
        if r.status_code == 503 and attempt < retries:
            st.http_errors["503"] += 1
            st.retries += 1
            await asyncio.sleep(min(4.0, 0.5 * 2 ** attempt) * random.uniform(0.5, 1.5))
            continue
        if r.status_code != 200:
            st.http_errors[str(r.status_code)] += 1
            raise Failed(f"{step}: HTTP {r.status_code}")
        return r.json()
    raise Failed(f"{step}: retries exhausted")


def _open_pdf(data: bytes) -> bool:
    import pypdfium2 as pdfium

    try:
        return len(pdfium.PdfDocument(data)) >= 1
    except Exception:  # noqa: BLE001
        return False


async def one_call(client, st: Stage, n: int, args) -> None:
    think = lambda: asyncio.sleep(random.uniform(args.think_min, args.think_max))
    village = VILLAGE_A[n % 10] + VILLAGE_B[(n // 10) % 8]
    days = 5 + n % 20
    card_tail = 100 + n % 800
    req = (f"मेरा नाम रमेश है, जॉब कार्ड बीएच 05 002 014 001 बटा {card_tail}, "
           f"{START[0]} {MONTHS[START[1] - 1]} से {days} दिन काम चाहिए")
    st.started += 1
    t_call = time.perf_counter()
    try:
        r = await post(client, st, "start call", "/api/calls", {"lang": "hi", "caller_id": f"+91 9{n:09d}"},
                       args.retries)
        cid, seq = r["call_id"], [r.get("seq")]

        async def turn(step, text):  # sends back the last "seq", as the call screen does (v1.14.0)
            body = {"transcript": text} if seq[0] is None else {"transcript": text, "seq": seq[0]}
            out = await post(client, st, step, f"/api/calls/{cid}/turn", body, args.retries)
            seq[0] = out.get("seq", seq[0])
            return out
        await think()
        if (await turn("consent", "हाँ")).get("state") != "REQUEST":
            raise Failed("consent: not taken")
        await think()
        r = await turn("details", req)
        if r.get("focus") != "village":
            raise Failed(f"details: {r.get('state')}/{r.get('focus')}")
        await think()
        if (await turn("village", village)).get("state") != "READBACK":
            raise Failed("village: no read-back")
        await think()
        r = await turn("read-back yes (receipt sealed)", "हाँ")
        rec = r.get("receipt") or {}
        if r.get("state") != "SHARE" or not rec.get("id"):
            raise Failed(f"receipt: {r.get('state')}")
        if rec.get("village") != village or rec.get("days") != days or \
                not str(rec.get("job_card") or "").endswith(f"/{card_tail}"):
            raise Failed("receipt: fields differ from what was said")
        await think()
        r = await turn("share? no", "नहीं")
        if not r.get("ended"):
            raise Failed("share: call did not end")
        if random.random() < args.pdf_sample:
            t = time.perf_counter()
            pdf = await client.get(rec["urls"]["application_pdf"])
            st.lat["download application PDF"].append((time.perf_counter() - t) * 1000)
            st.pdfs_checked += 1
            ok = pdf.status_code == 200 and pdf.content[:4] == b"%PDF" and \
                await asyncio.to_thread(_open_pdf, pdf.content)
            if not ok:
                raise Failed("pdf: not a valid PDF")
            st.pdfs_ok += 1
        st.completed += 1
        st.lat["whole call (incl. think time)"].append((time.perf_counter() - t_call) * 1000)
        st.expected[cid] = {"receipt": rec["id"], "village": village, "days": days, "card_tail": card_tail}
    except Failed as e:
        st.failures[str(e)[:80]] += 1
    except Exception as e:  # noqa: BLE001 - every failure is counted, never hidden
        st.failures[f"{type(e).__name__}: {e}"[:80]] += 1


async def session(client, st: Stage, sid: int, start_delay: float, stop_at: float, counter, args) -> None:
    await asyncio.sleep(start_delay)
    while time.monotonic() < stop_at:
        n = next(counter)
        await one_call(client, st, n, args)
        await asyncio.sleep(random.uniform(0.5, 2.0))


async def run_stage(base: str, st: Stage, duration: float, ramp: float, counter, args) -> None:
    limits = httpx.Limits(max_connections=st.sessions + 20, max_keepalive_connections=st.sessions + 20)
    async with httpx.AsyncClient(base_url=base, timeout=args.timeout, limits=limits) as client:
        st.t0 = time.monotonic()
        stop_at = st.t0 + ramp + duration
        tasks = [asyncio.create_task(session(client, st, i, ramp * i / max(1, st.sessions), stop_at, counter, args))
                 for i in range(st.sessions)]
        await asyncio.gather(*tasks)   # a call that is under way at the stop time is finished, never cut off
        st.t1 = time.monotonic()


def run_stage_procs(base: str, st: Stage, duration: float, ramp: float, args, stage_no: int) -> None:
    """The stage's sessions split over --procs client processes (one asyncio loop per core), merged here, so the
    load generator is not the bottleneck it becomes as one process at 1,000 sessions."""
    share = [st.sessions // args.procs + (1 if i < st.sessions % args.procs else 0) for i in range(args.procs)]
    jobs = []
    for i, k in enumerate(share):
        if not k:
            continue
        fd, raw = tempfile.mkstemp(prefix="kkr-soak-raw-", suffix=".json")  # created here, so no name race
        os.close(fd)
        cmd = [sys.executable, str(Path(__file__).resolve()), "--base-url", base, "--stages", f"{k}:{duration}",
               "--ramp", str(ramp), "--think-min", str(args.think_min), "--think-max", str(args.think_max),
               "--pdf-sample", str(args.pdf_sample), "--retries", str(args.retries), "--timeout", str(args.timeout),
               "--raw", raw, "--offset", str((stage_no * 100 + i + 1) * 10 ** 6)]
        jobs.append((subprocess.Popen(cmd, cwd=BACKEND), raw))
    t0s, t1s = [], []
    for proc, raw in jobs:
        proc.wait()
        text = Path(raw).read_text()
        if not text:
            raise RuntimeError(f"a load-generator process exited with code {proc.returncode} and wrote no report")
        d = json.loads(text)
        Path(raw).unlink(missing_ok=True)
        for k, v in d["lat"].items():
            st.lat[k].extend(v)
        st.started += d["started"]
        st.completed += d["completed"]
        st.retries += d["retries"]
        st.failures.update(d["failures"])
        st.http_errors.update(d["http_errors"])
        st.expected.update(d["expected"])
        st.pdfs_checked += d["pdfs_checked"]
        st.pdfs_ok += d["pdfs_ok"]
        t0s.append(d["t0"])
        t1s.append(d["t1"])
    st.t0, st.t1 = (min(t0s), max(t1s)) if t0s else (time.monotonic(), time.monotonic())


# ------------------------------------------------------------------ audit
def audit(data: str, database_url: str | None, stages: list[Stage]) -> dict:
    sys.path.insert(0, str(BACKEND))
    os.environ["DATA_DIR"] = data
    if database_url:
        os.environ["DATABASE_URL"] = database_url
    from app import seal  # noqa: E402
    from app.store import Store  # noqa: E402
    st = Store(Path(data))
    recs = {r["id"]: r for r in st.list_requests()}
    by_call = defaultdict(list)
    for r in recs.values():
        by_call[r.get("call_id")].append(r["id"])
    expected = {cid: e for s in stages for cid, e in s.expected.items()}
    missing = [cid for cid, e in expected.items() if e["receipt"] not in recs]
    dup_calls = [cid for cid, ids in by_call.items() if cid and len(ids) > 1]
    mismatched = [cid for cid, e in expected.items() if e["receipt"] in recs and (
        recs[e["receipt"]].get("village") != e["village"] or recs[e["receipt"]].get("days") != e["days"]
        or not str(recs[e["receipt"]].get("job_card") or "").endswith(f"/{e['card_tail']}"))]
    chain = seal.check_chain(st.chain_all())
    return {"receipts_in_db": len(recs), "completed_calls": len(expected), "missing_receipts": len(missing),
            "calls_with_more_than_one_receipt": len(dup_calls), "fields_mismatched": len(mismatched),
            "receipt_ids_unique": len(set(recs)) == len(recs), "chain_ok": chain["ok"],
            "chain_lines": chain["entries"]}


# ------------------------------------------------------------------ main
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--stages", default="10:60,50:60,100:60,250:60,500:60,1000:600",
                    help="sessions:seconds, comma-separated (default: the ladder, then 1,000 for 10 minutes)")
    ap.add_argument("--ramp", type=float, default=30, help="seconds to bring a stage's sessions in (default 30)")
    ap.add_argument("--think-min", type=float, default=2.0, help="caller think/speak time per turn, seconds")
    ap.add_argument("--think-max", type=float, default=6.0)
    ap.add_argument("--workers", type=int, default=1, help="uvicorn worker processes (more than 1 needs --redis)")
    ap.add_argument("--redis", default="", help="REDIS_URL: live calls in Redis (CALL_STATE=redis)")
    ap.add_argument("--database-url", default="", help="DATABASE_URL: PostgreSQL instead of SQLite")
    ap.add_argument("--pdf-mode", default="lazy", choices=["inline", "lazy", "background"])
    ap.add_argument("--pdf-sample", type=float, default=0.02, help="share of completed calls whose PDF is downloaded")
    ap.add_argument("--retries", type=int, default=3)
    ap.add_argument("--timeout", type=float, default=30)
    ap.add_argument("--min-completion", type=float, default=0.99)
    ap.add_argument("--max-error-rate", type=float, default=0.01)
    ap.add_argument("--max-p95", type=float, default=1000, help="p95 of all turns, ms")
    ap.add_argument("--report", default="soak-report.json")
    ap.add_argument("--base-url", default="", help="test a server that is already running (no audit)")
    ap.add_argument("--procs", type=int, default=1, help="client processes for the sessions (default 1)")
    ap.add_argument("--raw", default="", help=argparse.SUPPRESS)       # (a --procs child: raw results to this file)
    ap.add_argument("--offset", type=int, default=0, help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.raw:  # a client process of --procs: run the one stage against --base-url and hand back raw numbers
        n, secs = (float(x) for x in args.stages.split(":"))
        st = Stage("child", int(n))
        asyncio.run(run_stage(args.base_url.rstrip("/"), st, secs, min(args.ramp, secs), iter(range(args.offset,
                                                                                                    10 ** 12)), args))
        Path(args.raw).write_text(json.dumps({
            "lat": st.lat, "started": st.started, "completed": st.completed, "retries": st.retries,
            "failures": dict(st.failures), "http_errors": dict(st.http_errors), "expected": st.expected,
            "pdfs_checked": st.pdfs_checked, "pdfs_ok": st.pdfs_ok, "t0": st.t0, "t1": st.t1}))
        return 0
    plan = [(int(a), float(b)) for a, b in (x.split(":") for x in args.stages.split(","))]
    args.max_sessions = max(n for n, _ in plan)
    if args.workers > 1 and not args.redis:
        raise SystemExit("--workers > 1 needs --redis (calls must be shared by the worker processes)")

    data = tempfile.mkdtemp(prefix="kkr-soak-")
    server = None
    if args.base_url:
        base = args.base_url.rstrip("/")
    else:
        port = free_port()
        base = f"http://127.0.0.1:{port}"
        server = start_server(args, data, port)
    sampler = Sampler(server.pid if server else os.getpid())
    sampler.start()
    probe = Probe(base)
    probe.start()
    stages, counter = [], iter(range(10 ** 9))
    print(f"Soak test: {plan} | workers {args.workers} | client processes {args.procs} | call state "
          f"{'redis' if args.redis else 'memory'} | "
          f"db {'postgresql' if args.database_url else 'sqlite'} | pdf {args.pdf_mode} | think "
          f"{args.think_min}-{args.think_max} s | {os.cpu_count()} CPUs", flush=True)
    try:
        for n, secs in plan:
            st = Stage(f"{n} sessions", n)
            sampler.mark = probe.mark = st.name
            if args.procs > 1:
                run_stage_procs(base, st, secs, min(args.ramp, secs), args, len(stages))
            else:
                asyncio.run(run_stage(base, st, secs, min(args.ramp, secs), counter, args))
            sampler.mark = probe.mark = "between"
            stages.append(st)
            turns = [x for k, v in st.lat.items() if k not in ("whole call (incl. think time)",
                                                              "download application PDF") for x in v]
            wall = st.t1 - st.t0
            print(f"  {st.name:>14s}: {st.completed}/{st.started} calls completed in {wall:.0f} s, "
                  f"turn p50 {pct(turns, .5):.0f} ms p95 {pct(turns, .95):.0f} ms p99 {pct(turns, .99):.0f} ms, "
                  f"{len(turns) / wall:.1f} req/s, failures {sum(st.failures.values())}, retries {st.retries} | "
                  f"probe p50 {probe.stage(st.name)['latency'].get('p50_ms')} ms "
                  f"p95 {probe.stage(st.name)['latency'].get('p95_ms')} ms", flush=True)
    finally:
        sampler.running = probe.running = False
        probe.join(timeout=35)
        if server:
            server.terminate()
            try:
                server.wait(timeout=60)
            except subprocess.TimeoutExpired:
                server.kill()
    result = {"tool": "backend/tools/soak_test.py", "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "what_a_session_is": "an HTTP client running complete web conversations through the call API with "
                                   "think time; no audio, no PSTN, no speech or AI provider (rules-only server)",
              "environment": {"cpus": os.cpu_count(), "python": sys.version.split()[0],
                              "platform": platform.platform(), "load_generator_on_same_machine": not args.base_url},
              "config": {k: v for k, v in vars(args).items() if k not in ("base_url",)},
              "stages": [], "assertions": []}
    for st in stages:
        wall = st.t1 - st.t0
        turns = [x for k, v in st.lat.items() if k not in ("whole call (incl. think time)",
                                                          "download application PDF") for x in v]
        failed = sum(st.failures.values())
        done = st.completed + failed
        s = {"stage": st.name, "sessions": st.sessions, "wall_s": round(wall, 1), "calls_started": st.started,
             "calls_completed": st.completed, "calls_failed": failed,
             "completion_rate": round(st.completed / done, 4) if done else 0.0,
             "error_rate": round(failed / done, 4) if done else 0.0,
             "calls_per_min": round(st.completed / wall * 60, 1) if wall else 0,
             "requests_per_s": round(len(turns) / wall, 1) if wall else 0,
             "latency_all_requests": summary(turns), "latency_by_step": {k: summary(v) for k, v in st.lat.items()},
             "retries": st.retries, "http_errors": dict(st.http_errors), "failures": dict(st.failures.most_common(10)),
             "pdfs_checked": st.pdfs_checked, "pdfs_valid": st.pdfs_ok, "resources": sampler.stage(st.name),
             "probe_one_caller_in_a_quiet_process": probe.stage(st.name)}
        result["stages"].append(s)
        result["assertions"] += [
            {"name": f"{st.name}: completion >= {args.min_completion}", "ok": s["completion_rate"] >= args.min_completion,
             "value": s["completion_rate"]},
            {"name": f"{st.name}: error rate <= {args.max_error_rate}", "ok": s["error_rate"] <= args.max_error_rate,
             "value": s["error_rate"]},
            {"name": f"{st.name}: p95 of all requests <= {args.max_p95} ms",
             "ok": s["latency_all_requests"].get("p95_ms", 1e9) <= args.max_p95,
             "value": s["latency_all_requests"].get("p95_ms")},
            {"name": f"{st.name}: every downloaded PDF valid", "ok": st.pdfs_ok == st.pdfs_checked,
             "value": f"{st.pdfs_ok}/{st.pdfs_checked}"}]
    if not args.base_url:
        a = audit(data, args.database_url or None, stages)
        result["audit"] = a
        result["assertions"] += [
            {"name": "audit: every completed call has its receipt", "ok": a["missing_receipts"] == 0,
             "value": a["missing_receipts"]},
            {"name": "audit: no call has two receipts", "ok": a["calls_with_more_than_one_receipt"] == 0,
             "value": a["calls_with_more_than_one_receipt"]},
            {"name": "audit: every receipt's fields are what was said", "ok": a["fields_mismatched"] == 0,
             "value": a["fields_mismatched"]},
            {"name": "audit: receipt numbers unique", "ok": a["receipt_ids_unique"], "value": a["receipt_ids_unique"]},
            {"name": "audit: record book verifies from line 1", "ok": a["chain_ok"], "value": a["chain_lines"]}]
    result["passed"] = all(x["ok"] for x in result["assertions"])
    Path(args.report).write_text(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"\nassertions: {sum(x['ok'] for x in result['assertions'])}/{len(result['assertions'])} passed"
          f" | report: {args.report}")
    for x in result["assertions"]:
        if not x["ok"]:
            print("  FAILED", x["name"], x["value"])
    if "audit" in result:
        print("audit:", json.dumps(result["audit"]))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
