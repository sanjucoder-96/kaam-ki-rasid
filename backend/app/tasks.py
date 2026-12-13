"""Background jobs: an RQ worker queue with BACKGROUND_JOBS=rq (and REDIS_URL), a daemon thread otherwise.

Why RQ (Redis Queue) and not Celery or ARQ: the jobs here are short, synchronous Python functions (Twilio REST calls
today; PDF rendering and scheduled follow-up calls next). RQ runs exactly that with one dependency on the Redis the
deployment already has, gives retries, timeouts and a failed-job registry, and needs no broker configuration.
Celery's routing, beat and result backends are more than this needs; ARQ is asyncio-only, while this code is
synchronous. Start a worker next to the app with:  rq worker kkr --url $REDIS_URL   (same code, same environment;
docker compose --profile scale up starts one).

Fault tolerance: if Redis cannot be reached when a job is submitted, the job runs on a thread in the app instead,
so a Redis outage never loses a recording or blocks a call. The queue is used only when BACKGROUND_JOBS=rq, so
setting REDIS_URL for shared sign-in state can never leave jobs waiting for a worker that was not started.
"""
from __future__ import annotations

import logging
import threading

from . import config, metrics

log = logging.getLogger("kkr.tasks")
QUEUE_NAME = "kkr"
RETRIES = (5, 30, 120)   # seconds between retries on an RQ worker
JOB_TIMEOUT = 60         # seconds a job may run on an RQ worker
_queue = None
_queue_lock = threading.Lock()


def queue(connection=None):
    """The RQ queue (created once). `connection`: a Redis client to use instead of REDIS_URL (tests)."""
    global _queue
    with _queue_lock:
        if _queue is None or connection is not None:
            from redis import Redis  # only needed with REDIS_URL (pip install -r requirements-scale.txt)
            from rq import Queue

            _queue = Queue(QUEUE_NAME, connection=connection or Redis.from_url(config.REDIS_URL))
        return _queue


def submit(fn, *args) -> str:
    """Run fn(*args) in the background. Returns where it went: "rq" (a worker) or "thread" (this process)."""
    name = getattr(fn, "__name__", "job")
    if config.BACKGROUND_JOBS == "rq" and config.REDIS_URL:
        try:
            from rq import Retry

            queue().enqueue(fn, *args, retry=Retry(max=len(RETRIES), interval=list(RETRIES)), job_timeout=JOB_TIMEOUT)
            metrics.JOBS.inc(job=name, ran_on="rq")
            return "rq"
        except Exception as e:  # noqa: BLE001 - Redis down: the job still runs, here
            log.warning("Background queue unavailable (%s): running %s on a thread", type(e).__name__, name)
            metrics.FALLBACKS.inc(dependency="redis", reason="queue_unavailable")
    threading.Thread(target=fn, args=args, daemon=True, name=f"kkr-{name}").start()
    metrics.JOBS.inc(job=name, ran_on="thread")
    return "thread"
