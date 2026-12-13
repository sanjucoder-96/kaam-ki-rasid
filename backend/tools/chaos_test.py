"""Failure injection against the real server: what a dependency failure mid-load does to calls, receipts and the
record book, measured, with a machine-readable JSON report and a nonzero exit code when an assertion fails.

    cd backend && python tools/chaos_test.py --redis redis://127.0.0.1:6379/0 --database-url postgresql://... \\
        --redis-container kkr-redis --pg-stop "pg_ctl -D /var/lib/pg stop -m fast" --pg-start "pg_ctl ... start"
    python tools/chaos_test.py --only lost_responses,llm_outage --report /tmp/chaos.json

Each scenario starts its own server (uvicorn, the same app) and data folder, runs simulated callers through complete
web conversations (as tools/soak_test.py does), injects one failure at a fixed time, heals it, and audits the
database afterwards. Scenarios:

  lost_responses      20% of answers are lost on the way back; the client sends the same request again (same
                      Idempotency-Key), as the call screen does
  worker_kill         kill -9 one of three uvicorn workers, twice, mid-load (calls in Redis)
  restart_memory      the whole app restarts mid-load, live calls kept in process memory (the default)
  restart_redis       the same with CALL_STATE=redis
  redis_outage_1      Redis paused 10 s mid-load (docker pause), one app process
  redis_outage_3      the same with three app processes
  postgres_outage     PostgreSQL stopped 10 s mid-load, then started again
  db_connections_exhausted  another client holds every PostgreSQL connection slot for 10 s and the app's own
                      connections are cut, so each instance must reconnect into a full server
  duplicate_webhooks  every Twilio webhook of 40 phone calls sent twice at the same moment, signed like Twilio
  llm_outage          the LLM hangs, then answers 429, then recovers (the details turn of every call asks it)
  sarvam_outage       Sarvam text-to-speech hangs, then recovers

What counts: a call is COMPLETED only if it reached its sealed receipt with the fields the caller said. When the app
answers "sorry, say that again" (e.g. the receipt could not be saved while the database was down) the simulated
caller answers again, as a person would, at most 3 times per step; such calls are completed but also counted as
re-asked. A call that ended in an error, lost its state or got no receipt is FAILED. A fallback is never counted as
a success, and a scenario whose failure the app does not survive is reported as such, not skipped.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import random
import re
import shlex
import signal
import subprocess
import sys
import tempfile
import threading
import time
import uuid
import xml.etree.ElementTree as ET
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlencode

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent))
import soak_test as soak  # noqa: E402 - the same simulated caller, audit and /proc sampling

BACKEND = soak.BACKEND
TWILIO_TOKEN = "0123456789abcdef0123456789abcdef"   # made up: the server under test checks signatures with it
TWILIO_SID = "AC" + "0" * 32


# ------------------------------------------------------------------ the server under test
class Server:
    def __init__(self, args, workers=1, redis=False, database=True, env=None):
        self.args, self.workers = args, workers
        self.data = tempfile.mkdtemp(prefix="kkr-chaos-")
        self.port = soak.free_port()
        self.base = f"http://127.0.0.1:{self.port}"
        self.env = {k: v for k, v in os.environ.items()
                    if k not in ("SARVAM_API_KEY", "LLM_API_KEY", "TWILIO_AUTH_TOKEN", "TWILIO_ACCOUNT_SID",
                                 "HELPER_PIN", "DATABASE_URL", "REDIS_URL", "CALL_STATE", "PUBLIC_URL")}
        self.env.update(DATA_DIR=self.data, DEMO_TODAY=soak.TODAY, SEED_SAMPLE_DATA="false", LLM_PROVIDER="none",
                        PDF_MODE="lazy", MAX_LIVE_CALLS="20000")
        self.redis = bool(redis and args.redis)
        if self.redis:
            self.env.update(REDIS_URL=args.redis, CALL_STATE="redis")
        self.database_url = args.database_url if (database and args.database_url) else ""
        if self.database_url:
            self.env["DATABASE_URL"] = self.database_url
        self.env.update(env or {})
        self.proc: subprocess.Popen | None = None

    def start(self, wait: float = 60) -> None:
        cmd = [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(self.port),
               "--log-level", "warning", "--no-access-log", "--backlog", "4096", "--timeout-keep-alive", "30"]
        if self.workers > 1:
            cmd += ["--workers", str(self.workers)]
        self.proc = subprocess.Popen(cmd, cwd=BACKEND, env=self.env, stderr=subprocess.DEVNULL)
        end = time.time() + wait
        while time.time() < end:
            try:
                if httpx.get(f"{self.base}/api/health", timeout=1).status_code == 200:
                    return
            except httpx.HTTPError:
                pass
            time.sleep(0.2)
        raise RuntimeError("server did not start")

    def stop(self) -> None:
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()

    def worker_pids(self) -> list[int]:
        """uvicorn's worker processes only: its supervisor also runs multiprocessing's resource tracker as a child,
        which is not a worker (killing it tests nothing, and counting it overstates the workers alive)."""
        out = []
        for pid in soak._children(self.proc.pid) if self.proc else []:
            try:
                cmd = Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ")
            except OSError:
                continue
            if b"spawn_main" in cmd:
                out.append(pid)
        return out

    def metrics(self) -> dict:
        """kkr_* samples from /metrics (one process answers: exact only with one worker)."""
        try:
            text = httpx.get(f"{self.base}/metrics", timeout=5).text
        except httpx.HTTPError:
            return {}
        out = {}
        for line in text.splitlines():
            if line.startswith("kkr_") and " " in line:
                name, _, value = line.rpartition(" ")
                try:
                    out[name] = float(value)
                except ValueError:
                    pass
        return out


# ------------------------------------------------------------------ a fake AI / speech provider
class FakeProvider:
    """Answers like the LLM (OpenAI-style chat) and Sarvam TTS, or fails: mode 'ok', 'hang', '429' or '500'."""

    def __init__(self):
        self.mode, self.hits = "ok", Counter()
        fake = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                self.rfile.read(int(self.headers.get("Content-Length") or 0))
                mode = fake.mode
                fake.hits[mode] += 1
                if mode == "hang":
                    time.sleep(30)
                    return
                if mode in ("429", "500"):
                    self.send_response(int(mode))
                    self.send_header("Content-Length", "2")
                    self.end_headers()
                    self.wfile.write(b"{}")
                    return
                if self.path.endswith("/text-to-speech"):
                    body = json.dumps({"audios": ["UklGRgAAAABXQVZF"]}).encode()
                else:
                    body = json.dumps({"choices": [{"message": {"content": "{}"}}]}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.httpd.daemon_threads = True
        self.url = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def close(self):
        self.httpd.shutdown()


# ------------------------------------------------------------------ the simulated caller
class Run(soak.Stage):
    def __init__(self, name, sessions):
        super().__init__(name, sessions)
        self.reasked_calls = self.lost = self.replay_mismatch = 0
        self.errors: list[tuple[float, str]] = []    # (seconds since start, what) for every error or retry
        self.details_ms: list[tuple[float, float]] = []


async def post_key(client, st: Run, step: str, path: str, body: dict, key: str, retries: int) -> dict:
    for attempt in range(retries + 1):
        t = time.perf_counter()
        try:
            r = await client.post(path, json=body, headers={"Idempotency-Key": key})
        except httpx.HTTPError as e:
            st.http_errors[type(e).__name__] += 1
            st.errors.append((time.monotonic() - st.t0, type(e).__name__))
            if attempt == retries:
                raise soak.Failed(f"{step}: {type(e).__name__}")
            st.retries += 1
            await asyncio.sleep(min(4.0, 0.5 * 2 ** attempt) * random.uniform(0.5, 1.5))
            continue
        st.lat[step].append((time.perf_counter() - t) * 1000)
        if r.status_code == 503 and attempt < retries:
            st.http_errors["503"] += 1
            st.errors.append((time.monotonic() - st.t0, "503"))
            st.retries += 1
            await asyncio.sleep(min(4.0, 0.5 * 2 ** attempt) * random.uniform(0.5, 1.5))
            continue
        if r.status_code != 200:
            st.http_errors[str(r.status_code)] += 1
            st.errors.append((time.monotonic() - st.t0, str(r.status_code)))
            raise soak.Failed(f"{step}: HTTP {r.status_code}")
        return r.json()
    raise soak.Failed(f"{step}: retries exhausted")


async def send(client, st: Run, step: str, path: str, body: dict, args, lose: float) -> dict:
    key = uuid.uuid4().hex
    if lose and random.random() < lose:   # the answer is lost on the way back: send the same request again
        first = await post_key(client, st, step, path, body, key, args.retries)
        st.lost += 1
        second = await post_key(client, st, step, path, body, key, args.retries)
        if second != first:
            st.replay_mismatch += 1
        return second
    return await post_key(client, st, step, path, body, key, args.retries)


async def caller(client, st: Run, n: int, args, lose: float = 0.0) -> None:
    think = lambda: asyncio.sleep(random.uniform(args.think_min, args.think_max))
    village = soak.VILLAGE_A[n % 10] + soak.VILLAGE_B[(n // 10) % 8]
    days, card_tail = 5 + n % 20, 100 + n % 800
    req = (f"मेरा नाम रमेश है, जॉब कार्ड बीएच 05 002 014 001 बटा {card_tail}, "
           f"{soak.START[0]} {soak.MONTHS[soak.START[1] - 1]} से {days} दिन काम चाहिए")
    st.started += 1
    reasked = False
    try:
        r = await send(client, st, "start call", "/api/calls", {"lang": "hi", "caller_id": f"+91 9{n:09d}"}, args,
                       lose)
        cid, state, seq = r["call_id"], r.get("state"), r.get("seq")

        async def step(name, text, ok):
            nonlocal state, reasked, seq
            for _ in range(4):
                t = time.perf_counter()
                body = {"transcript": text} if seq is None else {"transcript": text, "seq": seq}  # as the call screen
                out = await send(client, st, name, f"/api/calls/{cid}/turn", body, args, lose)
                seq = out.get("seq", seq)
                if name == "details":
                    st.details_ms.append((time.monotonic() - st.t0, (time.perf_counter() - t) * 1000))
                if ok(out):
                    state = out.get("state")
                    return out
                if out.get("state") == state and not out.get("ended"):  # "sorry, say that again"
                    reasked = True
                    await think()
                    continue
                raise soak.Failed(f"{name}: unexpected {out.get('state')}/{out.get('focus')}")
            raise soak.Failed(f"{name}: re-asked 4 times")

        await think()
        await step("consent", "हाँ", lambda o: o.get("state") == "REQUEST")
        await think()
        await step("details", req, lambda o: o.get("focus") == "village")
        await think()
        await step("village", village, lambda o: o.get("state") == "READBACK")
        await think()
        r = await step("read-back yes (receipt sealed)", "हाँ", lambda o: o.get("state") == "SHARE")
        rec = r.get("receipt") or {}
        if not rec.get("id") or rec.get("village") != village or rec.get("days") != days:
            raise soak.Failed("receipt: missing or fields differ")
        await think()
        await step("share? no", "नहीं", lambda o: bool(o.get("ended")))
        st.completed += 1
        st.reasked_calls += reasked
        st.expected[cid] = {"receipt": rec["id"], "village": village, "days": days, "card_tail": card_tail}
    except soak.Failed as e:
        st.failures[re.sub(r"[0-9a-f]{12}", "<id>", str(e))[:80]] += 1
    except Exception as e:  # noqa: BLE001 - every failure is counted, never hidden
        st.failures[f"{type(e).__name__}: {e}"[:80]] += 1


async def load(base: str, st: Run, duration: float, ramp: float, args, lose: float = 0.0) -> None:
    counter = iter(range(10 ** 9))
    limits = httpx.Limits(max_connections=st.sessions + 20, max_keepalive_connections=st.sessions + 20)
    async with httpx.AsyncClient(base_url=base, timeout=args.timeout, limits=limits) as client:
        stop_at = st.t0 + ramp + duration

        async def one(i):
            await asyncio.sleep(ramp * i / max(1, st.sessions))
            while time.monotonic() < stop_at:
                await caller(client, st, next(counter), args, lose)
                await asyncio.sleep(random.uniform(0.2, 1.0))

        await asyncio.gather(*(one(i) for i in range(st.sessions)))
    st.t1 = time.monotonic()


def run_load(server: Server, name: str, args, fault=None, lose: float = 0.0, sessions=None, duration=None) -> Run:
    """Load for `duration` s; `fault(st)` (a coroutine) runs alongside and injects/heals the failure."""
    st = Run(name, sessions or args.sessions)

    async def main():
        st.t0 = time.monotonic()
        jobs = [load(server.base, st, duration or args.duration, args.ramp, args, lose)]
        if fault:
            jobs.append(fault(st))
        await asyncio.gather(*jobs)

    asyncio.run(main())
    return st


def sh(cmd: str) -> tuple[int, str]:
    p = subprocess.run(shlex.split(cmd), capture_output=True, text=True, timeout=120)
    return p.returncode, (p.stdout + p.stderr).strip()[-300:]


# ------------------------------------------------------------------ report pieces
def result_of(st: Run, server: Server, notes: dict, heal_at: float | None = None, fault_at: float | None = None,
              audit: bool = True) -> dict:
    failed = sum(st.failures.values())
    done = st.completed + failed
    turns = [x for k, v in st.lat.items() for x in v]
    errs = [t for t, _ in st.errors]
    out = {"calls_started": st.started, "calls_completed": st.completed, "calls_failed": failed,
           "completion_rate": round(st.completed / done, 4) if done else 0.0,
           "calls_re_asked_then_completed": st.reasked_calls, "failures": dict(st.failures.most_common(8)),
           "retries": st.retries, "http_errors": dict(st.http_errors), "latency_all_requests": soak.summary(turns),
           "wall_s": round(st.t1 - st.t0, 1), **notes}
    if st.lost:
        out.update(responses_lost_and_resent=st.lost, resent_answer_differed=st.replay_mismatch)
    if fault_at is not None and heal_at is not None:
        during = [t for t in errs if fault_at <= t <= heal_at + 1]
        after = [t for t in errs if t > heal_at + 1]
        out.update(fault_at_s=round(fault_at, 1), healed_at_s=round(heal_at, 1), errors_during_fault=len(during),
                   errors_after_heal=len(after),
                   seconds_from_heal_to_last_error=round(max(after) - heal_at, 1) if after else 0.0)
    if audit and server.data:
        out["audit"] = soak.audit(server.data, server.database_url or None, [st])
    return out


def integrity_assertions(name: str, r: dict) -> list[dict]:
    a = r.get("audit") or {}
    if not a:
        return []
    return [{"name": f"{name}: every completed call has its receipt", "ok": a["missing_receipts"] == 0,
             "value": a["missing_receipts"]},
            {"name": f"{name}: no call has two receipts", "ok": a["calls_with_more_than_one_receipt"] == 0,
             "value": a["calls_with_more_than_one_receipt"]},
            {"name": f"{name}: receipts hold what was said", "ok": a["fields_mismatched"] == 0,
             "value": a["fields_mismatched"]},
            {"name": f"{name}: record book verifies", "ok": a["chain_ok"], "value": a["chain_lines"]}]


# ------------------------------------------------------------------ scenarios
def sc_lost_responses(args):
    srv = Server(args, workers=3 if args.redis else 1, redis=True)
    srv.start()
    try:
        st = run_load(srv, "lost_responses", args, lose=0.2)
        before = srv.metrics()
    finally:
        srv.stop()
    r = result_of(st, srv, {"workers": srv.workers, "call_state": "redis" if srv.redis else "memory"})
    r["duplicates_answered_from_cache_one_worker_sample"] = {k: v for k, v in before.items() if "duplicates" in k}
    ok = [{"name": "lost_responses: every call completed", "ok": r["calls_failed"] == 0, "value": r["calls_failed"]},
          {"name": "lost_responses: a resent request got the first answer, word for word",
           "ok": r.get("resent_answer_differed", 0) == 0, "value": r.get("resent_answer_differed", 0)}]
    return r, ok + integrity_assertions("lost_responses", r)


def sc_worker_kill(args):
    if not args.redis:
        return {"skipped": "needs --redis (several workers share calls through Redis)"}, []
    srv = Server(args, workers=3, redis=True)
    srv.start()
    kills = []

    async def fault(st):
        for at in (args.fault_at, args.fault_at + 20):
            await asyncio.sleep(max(0.0, at - (time.monotonic() - st.t0)))
            pids = srv.worker_pids()
            if pids:
                victim = random.choice(pids)
                os.kill(victim, signal.SIGKILL)
                kills.append({"at_s": round(time.monotonic() - st.t0, 1), "pid": victim, "workers_before": len(pids)})
        await asyncio.sleep(5)
        kills.append({"workers_alive_5s_after_last_kill": len(srv.worker_pids())})

    try:
        st = run_load(srv, "worker_kill", args, fault=fault)
    finally:
        srv.stop()
    r = result_of(st, srv, {"workers": 3, "call_state": "redis", "kills": kills})
    alive = kills[-1].get("workers_alive_5s_after_last_kill", 0) if kills else 0
    ok = [{"name": "worker_kill: killed workers replaced", "ok": alive == 3, "value": alive},
          {"name": "worker_kill: completion >= 99%", "ok": r["completion_rate"] >= 0.99, "value": r["completion_rate"]}]
    return r, ok + integrity_assertions("worker_kill", r)


def _restart(args, redis: bool):
    name = "restart_redis" if redis else "restart_memory"
    if redis and not args.redis:
        return {"skipped": "needs --redis"}, []
    srv = Server(args, workers=1, redis=redis)
    srv.start()
    marks = {}

    async def fault(st):
        await asyncio.sleep(args.fault_at)
        marks["stopped_at"] = time.monotonic() - st.t0
        await asyncio.to_thread(srv.stop)
        await asyncio.sleep(2)
        await asyncio.to_thread(srv.start)
        marks["serving_again_at"] = time.monotonic() - st.t0

    try:
        st = run_load(srv, name, args, fault=fault)
    finally:
        srv.stop()
    r = result_of(st, srv, {"workers": 1, "call_state": "redis" if redis else "memory",
                            "down_s": round(marks.get("serving_again_at", 0) - marks.get("stopped_at", 0), 1)},
                  heal_at=marks.get("serving_again_at"), fault_at=marks.get("stopped_at"))
    if redis:
        ok = [{"name": f"{name}: calls carry on across the restart (completion >= 99%)",
               "ok": r["completion_rate"] >= 0.99, "value": r["completion_rate"]}]
    else:  # the default keeps live calls in memory: this run shows what that costs (no assertion on completion)
        ok = []
    return r, ok + integrity_assertions(name, r)


def sc_restart_memory(args):
    return _restart(args, False)


def sc_restart_redis(args):
    return _restart(args, True)


def _redis_outage(args, workers: int):
    name = f"redis_outage_{workers}"
    if not (args.redis and args.redis_container):
        return {"skipped": "needs --redis and --redis-container (docker pause/unpause)"}, []
    srv = Server(args, workers=workers, redis=True)
    srv.start()
    marks = {}

    async def fault(st):
        await asyncio.sleep(args.fault_at)
        marks["fault"] = time.monotonic() - st.t0
        marks["pause"] = await asyncio.to_thread(sh, f"docker pause {args.redis_container}")
        await asyncio.sleep(args.fault_for)
        marks["unpause"] = await asyncio.to_thread(sh, f"docker unpause {args.redis_container}")
        marks["heal"] = time.monotonic() - st.t0

    try:
        st = run_load(srv, name, args, fault=fault)
        m = srv.metrics() if workers == 1 else {}
    finally:
        sh(f"docker unpause {args.redis_container}")
        srv.stop()
    r = result_of(st, srv, {"workers": workers, "call_state": "redis", "outage_s": args.fault_for},
                  heal_at=marks.get("heal"), fault_at=marks.get("fault"))
    if m:
        r["metrics_after"] = {k: v for k, v in m.items() if "redis" in k or "fallback" in k}
    ok = []
    if workers == 1:
        ok.append({"name": f"{name}: one instance keeps every call going (completion >= 99%)",
                   "ok": r["completion_rate"] >= 0.99, "value": r["completion_rate"]})
    return r, ok + integrity_assertions(name, r)


def sc_redis_outage_1(args):
    return _redis_outage(args, 1)


def sc_redis_outage_3(args):
    return _redis_outage(args, 3)


def sc_postgres_outage(args):
    if not (args.database_url and args.pg_stop and args.pg_start):
        return {"skipped": "needs --database-url, --pg-stop and --pg-start"}, []
    srv = Server(args, workers=3 if args.redis else 1, redis=True)
    srv.start()
    marks = {}

    async def fault(st):
        await asyncio.sleep(args.fault_at)
        marks["fault"] = time.monotonic() - st.t0
        marks["stop"] = await asyncio.to_thread(sh, args.pg_stop)
        await asyncio.sleep(args.fault_for)
        marks["start"] = await asyncio.to_thread(sh, args.pg_start)
        marks["heal"] = time.monotonic() - st.t0

    try:
        st = run_load(srv, "postgres_outage", args, fault=fault)
    finally:
        srv.stop()
    r = result_of(st, srv, {"workers": srv.workers, "outage_s": args.fault_for, "pg_stop": marks.get("stop"),
                            "pg_start": marks.get("start")}, heal_at=marks.get("heal"), fault_at=marks.get("fault"))
    return r, integrity_assertions("postgres_outage", r)


def sc_db_connections_exhausted(args):
    """Database connection exhaustion: for fault-for seconds another client takes every connection slot PostgreSQL
    has, and the app's own connections are cut, so every instance must reconnect into a full server. Callers must
    get 503 "try again" (never a 500, never a half-saved receipt) and the app must reconnect by itself once slots
    free up. Each app instance holds one connection (store.py's lock serialises it), so a full server only bites on
    a reconnect: cutting the app's connections is what makes the exhaustion reach it."""
    if not args.database_url:
        return {"skipped": "needs --database-url (PostgreSQL)"}, []
    import psycopg

    srv = Server(args, workers=3 if args.redis else 1, redis=True)
    srv.start()
    marks: dict = {"slots_taken": 0, "app_connections_cut": 0}
    hogs: list = []

    def fill() -> None:
        while len(hogs) < 1000:                       # every free slot, superuser-reserved ones included
            try:
                hogs.append(psycopg.connect(args.database_url, autocommit=True, connect_timeout=3))
            except psycopg.OperationalError:
                break
        marks["slots_taken"] = max(marks["slots_taken"], len(hogs))

    def take_and_cut() -> None:
        fill()
        if hogs:
            mine = [h.info.backend_pid for h in hogs]
            rows = hogs[0].execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE backend_type = 'client backend' "
                "AND datname = current_database() AND pid <> ALL(%s)", (mine,)).fetchall()
            marks["app_connections_cut"] += len(rows)
            fill()                                    # take the slots the cut freed before the app gets them back

    def release() -> None:
        while hogs:
            try:
                hogs.pop().close()
            except Exception:  # noqa: BLE001
                pass

    async def fault(st):
        await asyncio.sleep(args.fault_at)
        marks["fault"] = time.monotonic() - st.t0
        end = time.monotonic() + args.fault_for
        while time.monotonic() < end:                 # keep the server full: a slot the app frees is taken again
            await asyncio.to_thread(take_and_cut)
            await asyncio.sleep(0.2)
        await asyncio.to_thread(release)
        marks["heal"] = time.monotonic() - st.t0

    try:
        st = run_load(srv, "db_connections_exhausted", args, fault=fault)
        m = srv.metrics() if srv.workers == 1 else {}
    finally:
        release()
        srv.stop()
    r = result_of(st, srv, {"workers": srv.workers, "exhausted_s": args.fault_for,
                            "slots_taken_by_the_test": marks["slots_taken"],
                            "app_connections_cut": marks["app_connections_cut"]},
                  heal_at=marks.get("heal"), fault_at=marks.get("fault"))
    if m:
        r["metrics_after"] = {k: v for k, v in m.items() if "reconnect" in k or "database" in k}
    bad = {k: v for k, v in r["http_errors"].items() if k.startswith("5") and k != "503"}
    ok = [{"name": "db_connections_exhausted: a full database answers 503 'try again', never 500",
           "ok": not bad, "value": bad or 0},
          {"name": "db_connections_exhausted: the app reconnected by itself (no errors 15 s after the slots came back)",
           "ok": r.get("seconds_from_heal_to_last_error", 0) <= 15, "value": r.get("seconds_from_heal_to_last_error")}]
    return r, ok + integrity_assertions("db_connections_exhausted", r)


def sc_duplicate_webhooks(args):
    sys.path.insert(0, str(BACKEND))
    from app import phone as ph  # the same signature code Twilio's is checked with

    srv = Server(args, workers=1, redis=False, env={
        "TWILIO_ACCOUNT_SID": TWILIO_SID, "TWILIO_AUTH_TOKEN": TWILIO_TOKEN, "TWILIO_NUMBER": "+15005550006",
        "PHONE_LANGUAGES": "hi", "PHONE_RECORD": "false", "PHONE_TTS": "twilio", "PHONE_TRIAL": "false"})
    srv.start()
    stats = Counter()
    expected = {}
    t0 = time.monotonic()

    async def twice(client, url, fields):
        pairs = list(fields.items())
        h = {"Content-Type": "application/x-www-form-urlencoded",
             "X-Twilio-Signature": ph.signature(TWILIO_TOKEN, url, pairs)}
        path = url[len(srv.base):]
        a, b = await asyncio.gather(client.post(path, content=urlencode(pairs), headers=h),
                                    client.post(path, content=urlencode(pairs), headers=h))
        stats["webhooks_sent_twice"] += 1
        if a.status_code != 200 or b.status_code != 200:
            raise soak.Failed(f"HTTP {a.status_code}/{b.status_code}")
        if a.text != b.text:
            stats["pairs_answered_differently"] += 1
        return ET.fromstring(a.text)

    async def call(client, n):
        csid = "CA" + f"{n:032x}"
        base = {"AccountSid": TWILIO_SID, "CallSid": csid, "From": f"+9198765{n:05d}", "To": "+15005550006",
                "Direction": "inbound", "CallStatus": "in-progress"}
        village = soak.VILLAGE_A[n % 10] + soak.VILLAGE_B[(n // 10) % 8]
        days, tail = 5 + n % 20, 100 + n
        req = (f"मेरा नाम रमेश है, जॉब कार्ड बीएच 05 002 014 001 बटा {tail}, "
               f"{soak.START[0]} {soak.MONTHS[soak.START[1] - 1]} से {days} दिन काम चाहिए")
        try:
            root = await twice(client, f"{srv.base}/phone/voice", {**base, "CallStatus": "ringing"})
            for answer in ({"Digits": "1"}, {"SpeechResult": req, "Confidence": "0.9"},
                           {"SpeechResult": village, "Confidence": "0.9"}, {"Digits": "1"}, {"Digits": "2"}):
                g = root.find("Gather")
                if g is None:
                    raise soak.Failed("no question where one was expected")
                root = await twice(client, g.get("action"), {**base, **answer})
                await asyncio.sleep(random.uniform(0.05, 0.3))
            if root.find("Hangup") is None:
                raise soak.Failed("call did not end")
            st_url = f"{srv.base}/phone/status"
            pairs = list({**base, "CallStatus": "completed", "CallDuration": "60"}.items())
            h = {"Content-Type": "application/x-www-form-urlencoded",
                 "X-Twilio-Signature": ph.signature(TWILIO_TOKEN, st_url, pairs)}
            s1, s2 = await asyncio.gather(client.post("/phone/status", content=urlencode(pairs), headers=h),
                                          client.post("/phone/status", content=urlencode(pairs), headers=h))
            if s1.status_code != 204 or s2.status_code != 204:
                raise soak.Failed(f"status HTTP {s1.status_code}/{s2.status_code}")
            stats["completed"] += 1
            expected[csid] = {"village": village, "days": days, "tail": tail}
        except soak.Failed as e:
            stats[f"failed: {e}"[:60]] += 1
        except Exception as e:  # noqa: BLE001
            stats[f"failed: {type(e).__name__}"] += 1

    async def main():
        async with httpx.AsyncClient(base_url=srv.base, timeout=30) as client:
            await asyncio.gather(*(call(client, n) for n in range(args.phone_calls)))

    try:
        asyncio.run(main())
        m = srv.metrics()
    finally:
        srv.stop()
    sys.path.insert(0, str(BACKEND))
    os.environ["DATA_DIR"] = srv.data
    os.environ.pop("DATABASE_URL", None)
    if srv.database_url:
        os.environ["DATABASE_URL"] = srv.database_url
    from app import seal
    from app.store import Store
    store = Store(Path(srv.data))
    recs = store.list_requests()
    by_caller = Counter(r.get("phone") for r in recs)
    doubled = 0
    for r in recs:
        said = [t.get("text") for t in r.get("transcript") or [] if t.get("who") == "caller"]
        doubled += any(a == b for a, b in zip(said, said[1:]))
    chain = seal.check_chain(store.chain_all())
    wrong = sum(1 for r in recs if not any(r.get("village") == e["village"] and r.get("days") == e["days"]
                                           for e in expected.values()))
    r = {"phone_calls": args.phone_calls, "completed": stats["completed"], "webhooks_sent_twice":
         stats["webhooks_sent_twice"], "pairs_answered_differently": stats["pairs_answered_differently"],
         "failures": {k: v for k, v in stats.items() if k.startswith("failed")}, "receipts": len(recs),
         "callers_with_more_than_one_receipt": sum(1 for v in by_caller.values() if v > 1),
         "receipts_with_an_answer_taken_twice": doubled, "receipts_not_matching_a_call": wrong,
         "chain_ok": chain["ok"], "chain_lines": chain["entries"], "wall_s": round(time.monotonic() - t0, 1),
         "receipts_with_a_transcript": sum(1 for x in recs if x.get("transcript")),
         "duplicates_counted_on_metrics": m.get('kkr_duplicates_suppressed_total{kind="phone_webhook"}')}
    ok = [{"name": "duplicate_webhooks: every call completed", "ok": r["completed"] == args.phone_calls,
           "value": r["completed"]},
          {"name": "duplicate_webhooks: one receipt per call", "ok": r["receipts"] == r["completed"]
           and r["callers_with_more_than_one_receipt"] == 0, "value": r["receipts"]},
          {"name": "duplicate_webhooks: both copies of a webhook got the same TwiML",
           "ok": r["pairs_answered_differently"] == 0, "value": r["pairs_answered_differently"]},
          {"name": "duplicate_webhooks: no answer applied twice", "ok": doubled == 0, "value": doubled},
          {"name": "duplicate_webhooks: record book verifies", "ok": chain["ok"], "value": chain["entries"]}]
    return r, ok


def sc_llm_outage(args):
    fake = FakeProvider()
    fake.mode = "hang"
    srv = Server(args, workers=1, redis=False, env={
        "LLM_PROVIDER": "openai", "LLM_API_KEY": "fake-key", "LLM_MODEL": "fake-model",
        "LLM_BASE_URL": fake.url + "/v1", "LLM_TIMEOUT_SECONDS": "8", "CIRCUIT_FAILURES": "3",
        "CIRCUIT_COOLDOWN_SECONDS": "10"})
    srv.start()
    phases = []

    async def fault(st):
        phases.append({"mode": "hang", "from_s": 0.0})
        await asyncio.sleep(args.duration * 0.4)
        fake.mode = "429"
        phases.append({"mode": "429", "from_s": round(time.monotonic() - st.t0, 1)})
        await asyncio.sleep(args.duration * 0.3)
        fake.mode = "ok"
        phases.append({"mode": "ok", "from_s": round(time.monotonic() - st.t0, 1)})

    try:
        st = run_load(srv, "llm_outage", args, fault=fault, sessions=min(args.sessions, 30))
        m = srv.metrics()
    finally:
        srv.stop()
        fake.close()
    d = sorted(st.details_ms)
    slow = [ms for _, ms in d if ms > 4000]
    r = result_of(st, srv, {"workers": 1, "phases": phases, "llm_requests_by_mode": dict(fake.hits),
                            "details_turns": len(d), "details_turns_over_4s": len(slow),
                            "details_p50_ms": round(soak.pct([ms for _, ms in d], .5), 1),
                            "details_turns_in_each_phase": [
                                {"mode": p["mode"], "turns": len(ms), **soak.summary(ms)} for p, ms in
                                ((p, [x for t, x in d if p["from_s"] <= t < (phases[i + 1]["from_s"] if i + 1 < len(
                                    phases) else 1e9)]) for i, p in enumerate(phases))],
                            "metrics_after": {k: v for k, v in m.items() if "circuit" in k or "llm" in k
                                              or "fallback" in k}})
    ok = [{"name": "llm_outage: every call completed on the rules", "ok": r["calls_failed"] == 0,
           "value": r["calls_failed"]},
          {"name": "llm_outage: the breaker stops the hanging LLM costing every call (slow turns < 1/3)",
           "ok": len(slow) < max(1, len(d)) / 3, "value": f"{len(slow)}/{len(d)}"}]
    return r, ok + integrity_assertions("llm_outage", r)


def sc_sarvam_outage(args):
    fake = FakeProvider()
    fake.mode = "hang"
    srv = Server(args, workers=1, redis=False, env={
        "SARVAM_API_KEY": "fake-key", "SARVAM_BASE_URL": fake.url, "SARVAM_TIMEOUT_SECONDS": "3",
        "LLM_PROVIDER": "none", "CIRCUIT_FAILURES": "3", "CIRCUIT_COOLDOWN_SECONDS": "5"})
    srv.start()
    tries = []
    try:
        with httpx.Client(base_url=srv.base, timeout=30) as c:
            r = c.post("/api/calls", json={"lang": "hi"}).json()
            lines = [(m.get("speak") or m.get("text"), m.get("lang") or "hi") for m in r.get("agent") or []]
            lines = [x for x in lines if x[0]]

            def say(phase):
                for text, lang in lines:
                    t = time.perf_counter()
                    resp = c.post("/api/tts", json={"text": text, "lang": lang})
                    if resp.status_code != 403:
                        tries.append({"phase": phase, "status": resp.status_code,
                                      "ms": round((time.perf_counter() - t) * 1000, 1)})
                        return

            for _ in range(8):
                say("hang")
            fake.mode = "ok"
            say("recovered, within cool-down")
            time.sleep(5.5)
            say("recovered, after cool-down")
            say("recovered")
        m = srv.metrics()
    finally:
        srv.stop()
        fake.close()
    hang = [x for x in tries if x["phase"] == "hang"]
    r = {"tts_requests": tries, "provider_requests_by_mode": dict(fake.hits),
         "metrics_after": {k: v for k, v in m.items() if "circuit" in k or "sarvam" in k or "fallback" in k}}
    fast = [x for x in hang[3:] if x["ms"] < 200]
    ok = [{"name": "sarvam_outage: after 3 timeouts the breaker answers at once (no 3 s wait)",
           "ok": len(hang) == 8 and len(fast) == len(hang) - 3, "value": [x["ms"] for x in hang]},
          {"name": "sarvam_outage: every failure is an honest 502, never fake audio",
           "ok": all(x["status"] == 502 for x in hang), "value": [x["status"] for x in hang]},
          {"name": "sarvam_outage: speech comes back after the cool-down", "ok": bool(tries) and tries[-1]["status"]
           == 200, "value": tries[-1]["status"] if tries else None}]
    return r, ok


SCENARIOS = {name[3:]: fn for name, fn in globals().items() if name.startswith("sc_")}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--only", default="", help="comma-separated scenario names (default: all)")
    ap.add_argument("--sessions", type=int, default=100)
    ap.add_argument("--duration", type=float, default=75, help="seconds of load per scenario after the ramp")
    ap.add_argument("--ramp", type=float, default=10)
    ap.add_argument("--fault-at", type=float, default=25, help="seconds into the load when the failure starts")
    ap.add_argument("--fault-for", type=float, default=10, help="seconds the failure lasts")
    ap.add_argument("--think-min", type=float, default=1.0)
    ap.add_argument("--think-max", type=float, default=3.0)
    ap.add_argument("--retries", type=int, default=5)
    ap.add_argument("--timeout", type=float, default=30)
    ap.add_argument("--phone-calls", type=int, default=40)
    ap.add_argument("--redis", default="", help="REDIS_URL for the scenarios that keep calls in Redis")
    ap.add_argument("--redis-container", default="", help="docker container of that Redis (paused for outages)")
    ap.add_argument("--database-url", default="", help="PostgreSQL (else SQLite)")
    ap.add_argument("--pg-stop", default="", help="command that stops PostgreSQL")
    ap.add_argument("--pg-start", default="", help="command that starts it again")
    ap.add_argument("--report", default="chaos-report.json")
    args = ap.parse_args()
    # the audit reads the same database as the servers: app.config reads these when first imported
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="kkr-chaos-audit-")
    os.environ.pop("DATABASE_URL", None)
    if args.database_url:
        os.environ["DATABASE_URL"] = args.database_url
    names = [x for x in args.only.split(",") if x] or list(SCENARIOS)
    report = {"tool": "backend/tools/chaos_test.py", "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "config": {k: v for k, v in vars(args).items()}, "scenarios": {}, "assertions": []}
    for name in names:
        print(f"--- {name}", flush=True)
        t = time.time()
        try:
            res, checks = SCENARIOS[name](args)
        except Exception as e:  # noqa: BLE001 - a scenario that crashes is a failed scenario, reported
            res, checks = {"error": f"{type(e).__name__}: {e}"}, [{"name": f"{name}: ran", "ok": False,
                                                                   "value": str(e)[:200]}]
        res["scenario_s"] = round(time.time() - t, 1)
        report["scenarios"][name] = res
        report["assertions"] += checks
        brief = {k: res[k] for k in ("calls_completed", "calls_failed", "completion_rate",
                                     "calls_re_asked_then_completed", "errors_during_fault",
                                     "seconds_from_heal_to_last_error", "completed", "receipts", "skipped", "error")
                 if k in res}
        print("   ", json.dumps(brief, ensure_ascii=False), flush=True)
        for c in checks:
            print(f"    {'ok ' if c['ok'] else 'FAIL'} {c['name']}: {c['value']}", flush=True)
        Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2))
    report["passed"] = all(c["ok"] for c in report["assertions"])
    Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"\nassertions: {sum(c['ok'] for c in report['assertions'])}/{len(report['assertions'])} passed | "
          f"report: {args.report}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
