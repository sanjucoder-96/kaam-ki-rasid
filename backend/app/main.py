"""Kaam Ki Rasid - FastAPI app. Serves the web app and the call API."""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import io
import ipaddress
import logging
import os
import re
import secrets
import threading
import time
from collections import OrderedDict
from contextlib import asynccontextmanager
from datetime import date, datetime, timedelta
from pathlib import Path
from html import escape
from urllib.parse import parse_qsl
from zoneinfo import ZoneInfo

from fastapi import FastAPI, File, Form, Header, HTTPException, Request, UploadFile
from fastapi.encoders import jsonable_encoder
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import authstate, callstate, config, db, letters, llm, metrics, pdfgen, phone, rules, seal, speech, tasks, verify_page
from . import prompts as P
from .dialogue import Call, Services
from .nlu.translit import is_latin, to_roman
from .seed import sample_records
from .store import Store, receipt_number

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logging.getLogger("fontTools").setLevel(logging.WARNING)
log = logging.getLogger("kkr")

TZ = ZoneInfo(config.TIMEZONE)
store = Store(config.DATA_DIR)


@asynccontextmanager
async def lifespan(_app):
    log.info("Data dir: %s", config.DATA_DIR)
    log.info("Voice: %s | Extractor: %s | Helper PIN: %s | Phone line: %s",
             "Sarvam AI" if speech.enabled() else "browser (no key)", config.llm_provider() or "rules (no key)",
             "on" if auth_on() else "off (the dashboard answers only on this computer and its local network)",
             "Twilio" if phone.enabled() else "off")
    problem = phone.token_problem(config.TWILIO_AUTH_TOKEN)
    if problem:  # the token is never logged, only what is wrong with its shape
        log.warning("TWILIO_AUTH_TOKEN can't be the token Twilio signs calls with: %s. Every call will get "
                    "'403 bad signature'. Use the Auth Token from Twilio Console > Account Info, then recreate the "
                    "container (docker compose up -d --force-recreate).", problem)
    try:
        _seed_once()
    except Exception as e:  # noqa: BLE001
        log.warning("Could not seed sample data: %s", e)
    phone.check_account_soon()  # v1.5.0: a trial account gets the step limit and no Odia (needs <Record>)
    yield


app = FastAPI(title="Kaam Ki Rasid", version="1.15.0", lifespan=lifespan)

# v1.11.0: calls in progress, in this process or in Redis (CALL_STATE=redis), never evicted while talking; plus the
# phone line's side tables. All three answer like dicts, so the code below reads them as before.
_calls, _phone_meta, _phone_sids = callstate.make(lambda origin, as_of: services(origin, as_of))
metrics.Gauge("kkr_live_calls", "Calls in progress held by this process (web and phone; finished calls not counted).",
              read=lambda: _calls.live())
_calls_lock = threading.RLock()              # guards the phone side tables' multi-step updates
_tts_cache: "OrderedDict[tuple, bytes]" = OrderedDict()
_spoken: "OrderedDict[tuple, None]" = OrderedDict()  # lines the agent said: the only text /api/tts will voice
_spoken_lock = threading.Lock()

MAX_AUDIO = 25 * 1024 * 1024   # a whole call recording
MAX_STT = 4 * 1024 * 1024      # one utterance: at most 25 s of 16 kHz WAV, about 0.8 MB
MAX_IMAGE = 12 * 1024 * 1024
AUDIO_EXT = {"audio/webm": "webm", "audio/ogg": "ogg", "audio/mp4": "m4a", "audio/mpeg": "mp3", "audio/wav": "wav",
             "audio/x-wav": "wav", "audio/wave": "wav", "video/webm": "webm"}
STATES = rules.STATES  # Bihar, Jharkhand, Odisha, Andhra Pradesh, Telangana, Karnataka


# ---------------------------------------------------------------- helper PIN (optional)
AUTH_COOKIE = "kkr_helper"
SESSION_SECONDS = 12 * 3600
OPEN_PATHS = {"/api/health", "/api/config", "/api/login", "/api/logout"}
OPEN_PREFIXES = ("/api/verify/",)  # receipt checks are public, like the /v/ page
# v1.10.0: wrong-PIN counts and signed-out sessions; in Redis (shared by every instance) when REDIS_URL is set.
_failed = authstate.make()
_secret: bytes | None = None
_secret_lock = threading.Lock()


def auth_on() -> bool:
    return bool(config.HELPER_PIN)


def _session_secret() -> bytes:
    """A random key kept in the data volume, so a sign-in survives a restart of the app."""
    global _secret
    with _secret_lock:
        if _secret is None:
            path = config.DATA_DIR / "session.key"
            try:
                data = path.read_bytes()
                if len(data) < 32:
                    raise ValueError("short key")
            except (OSError, ValueError):
                data = secrets.token_bytes(32)
                try:
                    path.write_bytes(data)
                    os.chmod(path, 0o600)
                except OSError as e:
                    log.warning("Could not save the sign-in key (sign-ins will end on restart): %s", e)
            _secret = data
        return _secret


def _sign(exp: int) -> str:
    # The PIN is part of the key, so changing HELPER_PIN signs everyone out.
    key = _session_secret() + config.HELPER_PIN.encode()
    return hmac.new(key, f"kkr-helper:{exp}".encode(), hashlib.sha256).hexdigest()


def _new_token() -> str:
    exp = int(time.time()) + SESSION_SECONDS
    return f"{exp}.{_sign(exp)}"


def _token_ok(tok: str) -> bool:
    exp_s, _, sig = (tok or "").partition(".")
    if not exp_s.isdigit() or not sig or int(exp_s) < time.time():
        return False
    # A signed-out session stays dead on every instance until it would have expired anyway.
    return hmac.compare_digest(sig, _sign(int(exp_s))) and not _failed.revoked(sig)


def _signed_in(request: Request) -> bool:
    return not auth_on() or _token_ok(request.cookies.get(AUTH_COOKIE) or "")


# v1.5.0: with no HELPER_PIN the app used to answer anyone who could reach it, and a tunnel for the phone line put
# every name, job card and recording on the internet. Now, with no PIN, the dashboard and its API answer only
# visitors on this computer or its local network who reach the app directly; anyone else is asked to set a PIN.
# The phone line's webhooks (signed by Twilio) and the public receipt check (/v/..., /api/verify/...) stay open.
_PROXY_HEADERS = ("x-forwarded-for", "forwarded", "x-real-ip", "cf-connecting-ip", "cf-ray", "true-client-ip",
                  "x-forwarded-host", "fly-client-ip")


def _local(request: Request) -> bool:
    """On this computer or its local network, and not through a tunnel or proxy (they add forwarding headers:
    cloudflared adds Cf-Connecting-Ip and X-Forwarded-For)."""
    if any(h in request.headers for h in _PROXY_HEADERS):
        return False
    host = request.client.host if request.client else ""
    if host == "testclient":  # Starlette's test client
        return True
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return False
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
        ip = ip.ipv4_mapped
    return not ip.is_global  # loopback, 10.x, 172.16-31.x, 192.168.x, link-local, Docker's bridge, a hotspot


def _remote_without_pin(request: Request) -> bool:
    return not auth_on() and not _local(request)


@app.middleware("http")
async def guard(request: Request, call_next):
    path = request.url.path
    guarded = path.startswith("/api/") and path not in OPEN_PATHS and not path.startswith(OPEN_PREFIXES)
    if guarded and _remote_without_pin(request):
        resp = JSONResponse({"detail": "helper_pin_needed"}, status_code=403)
    elif guarded and not _signed_in(request):
        resp = JSONResponse({"detail": "helper_login_required"}, status_code=401)
    else:
        resp = await call_next(request)
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("X-Frame-Options", "DENY")
    resp.headers.setdefault("Referrer-Policy", "same-origin")
    if path.startswith("/api/"):
        resp.headers.setdefault("Cache-Control", "no-store")  # names, phone numbers and recordings
    return resp


@app.middleware("http")
async def observe(request: Request, call_next):
    """v1.9.1: every request counted and timed for Prometheus, by route template (a fixed set of series)."""
    t0 = time.perf_counter()
    status = 500
    try:
        resp = await call_next(request)
        status = resp.status_code
        return resp
    finally:
        route = getattr(request.scope.get("route"), "path", None) or (
            "static" if not request.url.path.startswith(("/api/", "/phone/", "/v/", "/metrics")) else "unmatched")
        metrics.HTTP_REQUESTS.inc(method=request.method, route=route, status=str(status))
        metrics.HTTP_LATENCY.observe(time.perf_counter() - t0, route=route)


def now() -> datetime:
    n = datetime.now(TZ)
    if config.DEMO_TODAY:
        try:
            d = date.fromisoformat(config.DEMO_TODAY)
            return n.replace(year=d.year, month=d.month, day=d.day)
        except ValueError:
            pass
    return n


store.clock = lambda: now().isoformat(timespec="seconds")


def _req_dir(rid: str) -> Path:
    return store.media_dir / rid


# ---------------------------------------------------------------- receipt checks (see seal.py)
_HOST_RE = re.compile(r"[A-Za-z0-9.\-]{1,253}(:\d{1,5})?|\[[0-9A-Fa-f:.]{2,45}\](:\d{1,5})?")
PUBLIC_URL_RE = re.compile(r"https?://[A-Za-z0-9.\-]{1,253}(:\d{1,5})?(/[A-Za-z0-9._~\-/]*)?")
RECEIPT_RE = re.compile(r"[A-Z0-9-]{1,40}")


def _origin_of(request: Request) -> str:
    """The address the helper used to open the app, e.g. a tunnel's https address."""
    host = request.headers.get("host", "")
    if not _HOST_RE.fullmatch(host):
        return ""
    proto = request.headers.get("x-forwarded-proto", "").split(",")[0].strip().lower()
    return f"{proto if proto in ('http', 'https') else request.url.scheme}://{host}"


def _verify_base(origin: str = "") -> str:
    return (store.get_settings().get("public_url") or config.PUBLIC_URL or origin or "http://localhost:8080").rstrip("/")


def _first_line(rid: str) -> dict | None:
    return next((e for e in store.chain_for(rid) if e["kind"] == "request"), None)


def _verify_path(rid: str, line: dict) -> str:
    return f"/v/{rid}?h={line['hash'][:seal.QR_CODE]}&n={line['seq']}"


def _verify_info(rec: dict, origin: str = "") -> dict | None:
    """What the PDF prints: the QR code's address, the fingerprint and the line number."""
    line = _first_line(rec["id"])
    if not line:
        return None  # sample data and receipts from before sealing
    base = _verify_base(origin)
    return {"url": base + _verify_path(rec["id"], line), "base": base, "code": seal.groups(line["hash"]),
            "line": line["seq"]}


def _make_application(rec: dict, origin: str = "", to_po: bool = False) -> dict:
    return pdfgen.make_application(rec, _req_dir(rec["id"]), verify=_verify_info(rec, origin), to_po=to_po)


_render_locks: dict[str, threading.Lock] = {}
_render_locks_mx = threading.Lock()


def _application_for_call(rec: dict, origin: str = "", to_po: bool = False) -> dict:
    """v1.12.0: the receipt turn's PDF, per PDF_MODE. The receipt is already sealed when this runs; only the drawing
    of its paper copy may wait. A pending copy is drawn on first download, so a lost job never loses the PDF."""
    if to_po or config.PDF_MODE == "inline":
        return _make_application(rec, origin, to_po)
    if config.PDF_MODE == "background":
        tasks.submit(render_application, rec["id"], origin)
    return {"application_pending": True, "application_origin": origin or ""}


def render_application(rid: str, origin: str | None = None) -> dict | None:
    """Draw a receipt's application PDF and preview if they are still pending (a background job, or the first
    download). Safe to run twice: the second run finds the files and does nothing."""
    with _render_locks_mx:
        lk = _render_locks.setdefault(rid, threading.Lock())
    with lk:
        rec = store.get_request(rid)
        if not rec:
            return None
        if rec.get("application_pdf") and Path(rec["application_pdf"]).exists():
            return rec
        t0 = time.perf_counter()
        files = _make_application(rec, rec.get("application_origin", "") if origin is None else origin)
        metrics.PDF_RENDER.observe(time.perf_counter() - t0, kind="application")
        files["application_pending"] = False
        out = store.update_request(rid, files)
    with _render_locks_mx:
        _render_locks.pop(rid, None)
    return out


def _make_allowance(rec: dict, origin: str = "") -> dict:
    return pdfgen.make_allowance(rec, _req_dir(rec["id"]), store.get_settings(), verify=_verify_info(rec, origin))


def _make_letter(kind: str, rec: dict, origin: str = "", as_of: date | None = None) -> dict:
    return letters.make_letter(kind, rec, _req_dir(rec["id"]), store.get_settings(), verify=_verify_info(rec, origin),
                               today=as_of or now().date(), demo_date=as_of)


def _clock(as_of: date | None = None):
    """now(), or for a demo check-in that jumped ahead, the same time of day on that date."""
    if not as_of:
        return now
    return lambda: now().replace(year=as_of.year, month=as_of.month, day=as_of.day)


def _demo_case(as_of: date):
    """v1.6.1: what a demo check-in call saves on the receipt's case (a refusal, a complaint, ...) carries the date it
    acted as of, so a letter drafted from the dashboard later can follow it (see _letter_as_of)."""
    def update(rid: str, changes: dict, event: str):
        marked = {k: ({**v, "demo_on": as_of.isoformat()} if isinstance(v, dict) else v) for k, v in changes.items()}
        return store.update_case(rid, marked, event)
    return update


TAMPERED = ("This receipt is in the tamper demo: its saved dates were moved two days on purpose, so its check page is red "
            "and its deadlines are off. Press 'Undo the change' on this receipt first, then try again.")


def _not_tampered(rec: dict) -> None:
    """v1.7.0: nothing new is saved, drafted or called about while the tamper demo has moved a receipt's dates (a
    stamp date was refused against the moved date, and letters would have quoted it)."""
    if rec.get("demo_tampered"):
        raise HTTPException(409, TAMPERED)


def _day(d: date) -> str:
    return f"{d.day} {d:%B %Y}"


def _app_today(rec: dict) -> date:
    """Today in the app for this receipt: the real date, or the demo date of a check-in call that jumped ahead (the
    date a letter drafted now carries)."""
    return _letter_as_of(rec) or now().date()


def _letter_as_of(rec: dict) -> date | None:
    """v1.6.1, demo only: after a check-in call that jumped ahead to its deadline (DEMO_TOOLS), a letter drafted from
    the dashboard is dated as of the latest such day and marked as a demo, so it never quotes a date after its own."""
    today = now().date()
    case = rec.get("case") or {}
    days = [rules._d(c.get("t")) for c in rec.get("checkins") or [] if c.get("demo_date")]
    days += [rules._d(v.get("demo_on")) for v in case.values() if isinstance(v, dict)]
    if config.DEMO_TOOLS:  # v1.7.0: and dates a helper typed in ahead of today (an order, a stamp, a filing ...):
        # a letter is never dated before a date it quotes (an appeal was dated 9 Feb against an order of 10 Feb)
        days += [rules._d((case.get(k) or {}).get(f)) for k, f in LETTER_DATES]
    days = [d for d in days if d and d > today]
    return max(days) if days else None


LETTER_DATES = (("application", "stamped_on"), ("refused", "on"), ("grievance", "filed_on"), ("order", "on"),
                ("appeal", "filed_on"), ("escalation", "sent_on"), ("wages", "muster_closed_on"))


def _save_new_receipt(rec: dict) -> dict:
    """store.save_new_receipt, counted for Prometheus (kkr_receipts_total). A call's second save returns its first
    receipt (v1.11.0) and is counted as a suppressed duplicate instead."""
    out = store.save_new_receipt(rec)
    if out.get("id") != rec.get("id"):
        metrics.DUPLICATES.inc(kind="receipt")
    else:
        metrics.RECEIPTS.inc(channel=str(rec.get("channel") or "web"), lang=str(rec.get("lang") or "hi"))
    return out


def services(origin: str = "", as_of: date | None = None) -> Services:
    """`origin`: the address the call was started from, used in the receipt's QR code if no public address is set.
    `as_of`: demo only (DEMO_TOOLS), a check-in call that acts as if today were its deadline. Everything it saves
    is marked as a demo, and the record book still notes the real time."""
    return Services(
        now=_clock(as_of), settings=store.get_settings, next_receipt_id=store.next_receipt_id,
        save_request=_save_new_receipt, update_request=store.update_request, get_request=store.get_request,
        add_checkin=store.add_checkin, update_case=_demo_case(as_of) if as_of else store.update_case,
        delete_phone_data=store.delete_phone_data,
        add_sms=store.add_sms,
        make_application=lambda rec, to_po=False: _application_for_call(rec, origin, to_po),
        make_allowance=lambda rec: _make_allowance(rec, origin),
        make_letter=lambda kind, rec: _make_letter(kind, rec, origin, as_of),
        llm_extract=llm.extract if config.llm_provider() else None, demo_date=as_of, origin=origin)


def _seed_once():
    s = store.get_settings()
    if not config.SEED_SAMPLE_DATA or s.get("samples_seeded"):
        return
    load_samples()
    store.put_settings({"samples_seeded": True})


def load_samples() -> int:
    n = 0
    for rec in sample_records(now()):
        if store.get_request(rec["id"]):
            continue
        store.save_request(rec)
        files = _make_application(rec)
        store.update_request(rec["id"], files)
        n += 1
    return n


# ---------------------------------------------------------------- views
def _file_url(rid: str, name: str) -> str:
    return f"/api/requests/{rid}/files/{name}"


def _seal_view(rec: dict, line: dict | None) -> dict | None:
    if not line:
        return None
    rid = rec["id"]
    return {"line": line["seq"], "code": seal.groups(line["hash"]), "path": _verify_path(rid, line),
            "qr": f"/api/requests/{rid}/qr.svg", "details_ok": seal.details_ok(rec, line),
            "demo_changed": bool(rec.get("demo_tampered"))}


_UNSET = object()


def view(rec: dict, line=_UNSET) -> dict:
    """What the web app gets for a receipt. `line`: its first line in the record book, if already looked up."""
    today = now().date()
    due = rules.effective_due(rec)  # v1.6.0: from the office's stamp date once a helper enters it
    status = rec.get("status") or "waiting"
    display = status
    if status in ("waiting", "overdue") and due:
        display = "overdue" if today > due or rules.confirmed_no_work(rec, due) else "waiting"
    color = {"work_given": "green", "waiting": "amber", "overdue": "red", "incomplete": "grey"}.get(display, "amber")
    rid = rec["id"]
    rel_local = P.REL.get(P.norm_lang(rec.get("lang")), {})
    names = [{"name": n["name"], "rel": n.get("rel"), "rel_local": rel_local.get(n.get("rel") or "", n.get("rel")),
              "roman": n["name"] if is_latin(n["name"]) else to_roman(n["name"])} for n in rec.get("names") or []]
    out = {k: v for k, v in rec.items() if k not in (
        "application_pdf", "application_png", "allowance_pdf", "stamped_photo", "job_card_photo", "audio", "seal",
        "demo_tampered", "letters", "po_application_pdf", "application_pending", "application_origin")}
    settings = store.get_settings()
    case = rec.get("case") or {}
    dates = rules.case_dates(rec, settings)
    out.update({
        "names": names,
        "village_roman": (rec["village"] if is_latin(rec["village"]) else to_roman(rec["village"]))
        if rec.get("village") else None,
        "display_status": display,
        "color": color,
        "due_date": due.isoformat() if due else None,
        "due_date_from_call": rec.get("due_date"),
        # v1.7.0: what the sealed receipt says, even while the tamper demo has moved the database copy
        "due_date_sealed": (rec.get("demo_tampered") or rec).get("due_date"),
        "created_at_sealed": (rec.get("demo_tampered") or rec).get("created_at"),
        "demo_tampered": bool(rec.get("demo_tampered")),
        "application_received_on": rules.stamped_on(rec).isoformat() if rules.stamped_on(rec) else None,
        # v1.6.0 item 7: the card was with the mukhiya (or someone else) on the call; a helper adds its number later
        "job_card": rules.job_card_of(rec),
        "card_held": rec.get("incomplete_reason") == "card_held" and not rules.card_added(rec),
        "card_added": rules.card_added(rec) or None,
        "due_provisional": bool(due and not rules.stamped_on(rec)),
        "days_left": (due - today).days if due else None,
        "checkin_before": (due - timedelta(days=5)).isoformat() if due else None,
        "checkin_due": due.isoformat() if due else None,
        "steps": rules.case_steps(rec, settings, today),
        "checkins_open": _open_checkins(rec, dates, today),
        "calls_stopped": bool(case.get("calls_stopped_on")),
        "job_card_photo": bool(rec.get("job_card_photo")),
        "seal": _seal_view(rec, _first_line(rid) if line is _UNSET else line),
        "urls": {
            "application_pdf": _file_url(rid, "application.pdf")
            if rec.get("application_pdf") or rec.get("application_pending") else None,
            "application_png": _file_url(rid, "application.png")
            if rec.get("application_png") or rec.get("application_pending") else None,
            "allowance_pdf": _file_url(rid, "allowance.pdf") if rec.get("allowance_pdf") else None,
            "po_application_pdf": _file_url(rid, "application-po.pdf") if rec.get("po_application_pdf") else None,
            "stamped_photo": _file_url(rid, "stamped") if rec.get("stamped_photo") else None,
            "job_card_photo": _file_url(rid, "jobcard") if rec.get("job_card_photo") else None,
            "audio": [_file_url(rid, f"audio-{i}") for i, _ in enumerate(rec.get("audio") or [])],
            "letters": {k: _file_url(rid, f"letter-{k}.pdf") for k in (rec.get("letters") or {})},
        },
        # v1.7.0: per recording part, is the agent's voice in it ("recorded", "partly", "not_recorded"; None = older)
        "audio_agent": [a.get("agent_voice") for a in (rec.get("audio") or [])],
    })
    return out


def _open_checkins(rec: dict, dates: dict, today: date) -> dict:
    """The check-in calls a helper can start for this receipt now, with the date each is due."""
    if not rules.has_clock(rec):  # (a card added later counts: its sealed line carries the due date)
        return {}
    case = rec.get("case") or {}
    due = dates.get("due")
    late = due and (today >= due or rules.confirmed_no_work(rec, due))
    out = {"due": dates.get("due")} if late else {"before": dates.get("before"), "due": dates.get("due")}
    if case.get("grievance") and not case.get("resolved_on"):
        out.update(enquiry=dates.get("enquiry"), resolve=dates.get("resolve"))
    if rec.get("status") == "work_given":
        out = {"wages": dates.get("wages")} if not case.get("wages_paid_on") else {}
    return {k: v.isoformat() for k, v in out.items() if v}


def _spoken_key(text: str, lang: str) -> str:
    return "kkr:spoken:" + hashlib.sha256(f"{lang}|{text}".encode()).hexdigest()[:32]


def _remember_spoken(msgs: list[dict]) -> None:
    lines = []
    with _spoken_lock:
        for m in msgs or []:
            lang = m.get("lang") or "hi"
            for text in (m.get("speak"), m.get("text")):
                if text:
                    _spoken[(text, lang)] = None
                    _spoken.move_to_end((text, lang))
                    lines.append((text, lang))
        while len(_spoken) > 5000:
            _spoken.popitem(last=False)
    r = getattr(_calls, "r", None)
    if r is not None and lines:  # v1.12.0: with calls in Redis, any instance may be asked to voice this line
        try:
            with r.pipeline(transaction=False) as pipe:
                for text, lang in lines:
                    pipe.set(_spoken_key(text, lang), 1, ex=7200)
                pipe.execute()
        except Exception:  # noqa: BLE001 - this instance still knows the line; another one falls back to the
            pass           # browser's voice for it (403), never to voicing text the agent did not say


def _was_spoken(text: str, lang: str) -> bool:
    if (text, lang) in _spoken:
        return True
    r = getattr(_calls, "r", None)
    if r is None:
        return False
    try:
        return bool(r.exists(_spoken_key(text, lang)))
    except Exception:  # noqa: BLE001
        return False


def _call_response(call: Call, resp: dict) -> dict:
    call.seq += 1          # v1.14.0: one more change the call screen has seen (see _check_seq)
    resp["seq"] = call.seq
    _remember_spoken(resp.get("agent"))
    if resp.get("receipt"):
        rec = store.get_request(resp["receipt"]["id"])
        resp["receipt"] = view(rec) if rec else None
    if resp.get("allowance") and call.request_id:
        resp["allowance"] = {"url": _file_url(call.request_id, "allowance.pdf")}
    if resp.get("letter") and call.request_id:
        resp["letter"] = {k: _file_url(call.request_id, f"letter-{k}.pdf") for k in resp["letter"]}
    if resp.get("po_application") and call.request_id:  # v1.6.0: the application for the block office
        resp["po_application"] = {"url": _file_url(call.request_id, "application-po.pdf")}
    if call.request_id and store.get_request(call.request_id):
        resp["request"] = view(store.get_request(call.request_id))
    resp["keypad"] = None if resp.get("ended") else phone.hint_for(call.state, call.pending)
    return resp


def _get_call(cid: str) -> Call:
    call = _calls.get(cid)
    if not call:
        raise HTTPException(404, "call not found")
    return call


def _lock_for(cid: str):
    """One request at a time per call (across instances with Redis); what it changed is saved before release."""
    return _calls.lock(cid)


@app.exception_handler(callstate.Busy)
async def _busy(request: Request, exc: callstate.Busy):
    # Back-pressure instead of dropping a call: the client (or Twilio) tries again shortly.
    return JSONResponse({"error": "busy", "detail": str(exc)}, status_code=503, headers={"Retry-After": "2"})


async def _db_unavailable(request: Request, exc: Exception):
    """v1.12.0: the database is out of reach (PostgreSQL restarting, a dropped connection, SQLite locked): "try
    again in a moment" (503 + Retry-After), which the app's own pages and the load tool retry with the same
    Idempotency-Key. Nothing was half-saved: each save is one transaction. Any other database error is a bug and
    stays a 500."""
    if not db.is_unavailable(exc):
        raise exc
    metrics.FALLBACKS.inc(dependency="database", reason="unavailable")
    log.warning("Database unavailable (%s): answered 503, try again", type(exc).__name__)
    return JSONResponse({"error": "busy", "detail": "The record book is briefly unavailable. Please try again."},
                        status_code=503, headers={"Retry-After": "2"})


for _err in db.unavailable_errors():
    app.add_exception_handler(_err, _db_unavailable)


# ---------------------------------------------------------------- API
@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/metrics", include_in_schema=False)
def prometheus_metrics(request: Request):
    """v1.9.1: Prometheus metrics (see metrics.py). With METRICS_TOKEN: bearer token; without: local network only."""
    if config.METRICS_TOKEN:
        got = (request.headers.get("authorization") or "").encode()
        if not hmac.compare_digest(got, f"Bearer {config.METRICS_TOKEN}".encode()):
            raise HTTPException(401, "metrics_token_needed")
    elif not _local(request):
        raise HTTPException(403, "metrics_are_local_only")
    metrics.BUILD.set(1, version=app.version)
    return Response(metrics.render(), media_type=metrics.CONTENT_TYPE)


class Login(BaseModel):
    pin: str = Field(max_length=64)


@app.post("/api/login")
def login(body: Login, request: Request):
    if not auth_on():
        return {"ok": True, "auth": False}
    ip = request.client.host if request.client else "?"
    if _failed.failures(ip) >= authstate.MAX_FAILED:
        metrics.LOGINS.inc(result="locked")
        raise HTTPException(429, "Too many wrong PINs. Wait five minutes.")
    if not hmac.compare_digest(body.pin.strip().encode(), config.HELPER_PIN.encode()):
        _failed.add_failure(ip)
        metrics.LOGINS.inc(result="wrong_pin")
        raise HTTPException(401, "Wrong PIN")
    _failed.clear_failures(ip)
    metrics.LOGINS.inc(result="ok")
    # Behind an HTTPS host such as Render, the app itself sees plain http: trust the proxy's header for this flag.
    https = request.url.scheme == "https" or \
        request.headers.get("x-forwarded-proto", "").split(",")[0].strip().lower() == "https"
    resp = JSONResponse({"ok": True, "auth": True})
    resp.set_cookie(AUTH_COOKIE, _new_token(), max_age=SESSION_SECONDS, httponly=True, samesite="strict",
                    secure=https)
    return resp


@app.post("/api/logout")
def logout(request: Request):
    tok = request.cookies.get(AUTH_COOKIE) or ""
    if auth_on() and _token_ok(tok):
        # Signing out ends this session everywhere, not just in this browser: a copied cookie stops working too.
        exp_s, _, sig = tok.partition(".")
        _failed.revoke(sig, int(exp_s) - time.time())
    resp = JSONResponse({"ok": True})
    resp.delete_cookie(AUTH_COOKIE)
    return resp


@app.get("/api/config")
def get_config(request: Request):
    if _remote_without_pin(request):  # v1.5.0: nothing about the app or its settings for an internet visitor
        return {"app": "Kaam Ki Rasid", "version": app.version, "auth": False, "signed_in": False,
                "remote_locked": True}
    if not _signed_in(request):
        return {"app": "Kaam Ki Rasid", "version": app.version, "auth": True, "signed_in": False}
    return {
        "auth": auth_on(), "signed_in": True,
        "app": "Kaam Ki Rasid", "version": app.version,
        "voice": "sarvam" if speech.enabled() else "browser",
        "sarvam_timeout": config.SARVAM_TIMEOUT_SECONDS,  # v1.5.0: the browser waits this + 2 s, then goes on alone
        "extractor": config.llm_provider() or "rules",
        "today": now().date().isoformat(),
        "demo_today": bool(config.DEMO_TODAY),
        "demo_tools": config.DEMO_TOOLS,
        "public_url": store.get_settings().get("public_url") or config.PUBLIC_URL,
        "phone": {"on": phone.enabled(), "dial": phone.can_dial() and bool(config.TWILIO_NUMBER),
                  "number": config.TWILIO_NUMBER, "odia": phone.enabled() and phone.odia_ok(),
                  "languages": phone.menu_languages() if phone.enabled() else [],
                  "record": phone.can_dial() and config.PHONE_RECORD},
        # the call languages: code, native name, English name, the browser's speech code, and whether a real
        # phone call can run in it here (Odia needs Sarvam on the phone line)
        "languages": [{"code": c, "label": P.NAMES[c], "en": P.NAMES_EN[c], "stt": P.BCP47[c], "html": P.HTML_LANG[c],
                       "months": P.MONTHS[c], "phone": phone.enabled() and phone.lang_ok(c)} for c in P.LANGS],
        "states": list(STATES),
        "settings": store.get_settings(),
    }


class StartCall(BaseModel):
    kind: str = "request"
    lang: str = "hi"
    caller_id: str | None = Field(None, max_length=40)
    request_id: str | None = Field(None, max_length=40)
    which: str | None = None
    jump: bool = False  # demo only: a check-in call that acts as if today were its deadline


class Turn(BaseModel):
    keys: str | None = Field(None, max_length=40, pattern=r"^[0-9*#]+$")  # the keypad, as on the phone line
    transcript: str | None = Field(None, max_length=2000)
    confidence: float | None = None
    peak: float | None = None
    event: str | None = Field(None, max_length=40)
    stt_lang: str | None = Field(None, max_length=20)
    stt_prob: float | None = None
    seq: int | None = Field(None, ge=0)  # v1.14.0: the last "seq" the call screen saw (_check_seq)


class Lang(BaseModel):
    lang: str = Field(max_length=10)
    seq: int | None = Field(None, ge=0)


def _checkin_plan(rec: dict, which: str, jump: bool) -> tuple[str, date | None]:
    """Which check-in call may start now, and for a demo jump, the date it acts as of."""
    if not rules.has_clock(rec):
        raise HTTPException(400, "incomplete requests have no check-in calls")
    case = rec.get("case") or {}
    if case.get("calls_stopped_on"):
        raise HTTPException(409, "The worker asked for no more calls on this receipt.")
    if which not in rules.CHECKIN_KINDS:
        raise HTTPException(400, f"which: must be one of {', '.join(rules.CHECKIN_KINDS)}")
    if which in ("enquiry", "resolve") and not case.get("grievance"):
        raise HTTPException(400, "No complaint has been filed for this receipt yet.")
    if which == "wages" and rec.get("status") != "work_given":
        raise HTTPException(400, "Wage check-ins are for receipts where work was given.")
    if which in ("before", "due") and rec.get("status") == "work_given":
        raise HTTPException(400, "Work was already given on this receipt.")
    if not jump:
        return which, None
    if not config.DEMO_TOOLS:
        raise HTTPException(403, "demo tools are off (DEMO_TOOLS=false)")
    day = rules.checkin_date(rec, which, store.get_settings())
    return which, (day if day and day > now().date() else None)


def _digits(phone_no: str | None) -> str:
    d = re.sub(r"\D", "", phone_no or "")
    return d[-10:] if len(d) >= 10 else ""


def _returning_receipt(caller: str, channel: str, settings: dict | None = None) -> str | None:
    """v1.6.0: the newest receipt made from this phone number, if returning callers are greeted on this channel
    (Settings: "phone" = the phone line only, the default; "all" = the call screen too, for a demo; "off")."""
    mode = (settings or store.get_settings()).get("greet_returning") or "phone"
    if mode == "off" or (mode == "phone" and channel != "phone"):
        return None
    want = _digits(caller)
    if not want:
        return None
    mine = [r for r in store.list_requests() if _digits(r.get("phone")) == want and not r.get("sample")
            and (r.get("names") or [{}])[0].get("name")]
    return max(mine, key=lambda r: receipt_number(r.get("id")))["id"] if mine else None


_started = callstate.SharedMap(getattr(_calls, "r", None), "kkr:idem:start:", ttl=3600)  # Idempotency-Key -> call


@app.post("/api/calls")
def start_call(body: StartCall, request: Request,
               idempotency_key: str | None = Header(default=None, max_length=100)):
    if idempotency_key:  # v1.11.0: a retried "start call" returns the call it already started
        with _calls_lock:
            first = _started.get(idempotency_key)
        if first and first.get("call_id") in _calls:
            metrics.DUPLICATES.inc(kind="call_start")
            return first
    settings = store.get_settings()
    caller = (body.caller_id or settings.get("caller_id") or "").strip()
    if body.kind == "checkin":
        rec = store.get_request(body.request_id) if body.request_id else None
        if not rec:
            raise HTTPException(404, "request not found")
        _not_tampered(rec)
        which, as_of = _checkin_plan(rec, body.which or "due", body.jump)
        call = Call(services(_origin_of(request), as_of), kind="checkin", lang=rec.get("lang", "hi"),
                    caller_id=rec.get("phone", ""), request_id=rec["id"], which=which)
    else:
        returning = _returning_receipt(caller, "web", settings)
        call = Call(services(_origin_of(request)), kind="request", lang=P.norm_lang(body.lang), caller_id=caller,
                    returning=returning)
    resp = call.start()
    metrics.CALLS.inc(channel="web", kind=call.kind, lang=call.lang)
    if call.svc.demo_date:
        resp["demo_date"] = call.svc.demo_date.isoformat()
    out = _call_response(call, resp)   # v1.15.0: before it is stored, so the stored copy has the seq the screen gets
    _calls.add(call)
    if idempotency_key:
        with _calls_lock:
            _started[idempotency_key] = jsonable_encoder(out)
            _started.trim(2000)
    return out


@app.post("/api/calls/{cid}/turn")
def call_turn(cid: str, body: Turn, idempotency_key: str | None = Header(default=None, max_length=100)):
    """v1.11.0: send an Idempotency-Key per turn. A retry with the same key (the answer was lost on the network)
    gets the first answer again; the turn is not run twice, so "yes" can never be counted for the next question."""
    _get_call(cid)
    with _lock_for(cid):
        call = _get_call(cid)  # inside the lock: the latest state, whichever instance answered the last turn
        if idempotency_key and call.idem_key == idempotency_key and call.idem_resp is not None:
            metrics.DUPLICATES.inc(kind="turn")
            return call.idem_resp
        _check_seq(call, body.seq)
        before = callstate.dump(call, 0)  # v1.13.0: to undo a turn an outage stopped half-way (_undo_turn)
        try:
            try:
                if body.keys:  # the same meanings as on the real phone line (phone.keypad_text)
                    text = phone.keypad_text(call.state, call.pending, body.keys,
                                             rules.default_state_for(call.lang, store.get_settings()))
                    resp = call.turn(text, event=None if text else "unclear", shown=f"⌨ {body.keys}")
                else:
                    resp = call.turn(body.transcript, confidence=body.confidence, peak=body.peak, event=body.event,
                                     stt_lang=body.stt_lang, stt_prob=body.stt_prob)
            except Exception as e:  # noqa: BLE001 - a bug on our side must not cut the caller off
                if _outage(e):
                    raise
                log.exception("Call %s: turn failed in state %s; asking again", cid, call.state)
                resp = call.recover()
            out = _call_response(call, resp)
        except Exception as e:
            if _outage(e):
                _undo_turn(call, before)
            raise
        if idempotency_key:
            call.idem_key, call.idem_resp = idempotency_key, jsonable_encoder(out)
        return out


def _check_seq(call: Call, seq: int | None) -> None:
    """v1.14.0: found by tools/chaos_test.py (redis_outage_3): with Redis away and a call's turns spread over several
    instances, an instance holding an older copy of the call answered a turn from it, and the call went back a
    question (9 of 714 calls failed). The call screen sends back the last `seq` it saw; a copy older than that, served
    while Redis is away, answers 503 "try again" so the retry can reach the instance with the newest copy (or Redis,
    once it is back). v1.15.0: also, for a few seconds, a copy just loaded from Redis that is older (see _stale_copy)."""
    if _stale_copy(call.id, seq, call.seq):
        metrics.CALLS_REFUSED.inc(reason="stale_copy")
        raise callstate.Busy("This call's latest answer is on another server. Please try again.")


_stale_since: dict[str, tuple[int, float]] = {}   # call id -> (the step the caller's side is at, first refused at)
_stale_mx = threading.Lock()


def _stale_copy(cid: str, ahead: int | None, have: int) -> bool:
    """Is this copy of the call older than the one the caller's side has seen (`ahead` > `have`)?
    * Served from this instance's own copy while Redis is away (v1.14.0): yes, "try again", so the retry can reach
      the instance with the newest copy.
    * v1.15.0, found by tools/chaos_test.py (redis_outage_3, 2 of 711 calls on 1.14.0): just after Redis comes back,
      an instance loads the copy in Redis while the newest copy is still waiting to be written back by the instance
      that served the call during the outage (its flusher runs every 2 s). "Try again" for up to
      STALE_COPY_WAIT_SECONDS; after that this copy answers, so a call whose newest copy died with its instance is
      never stuck (it is asked a question again instead).
    * The in-process store is the only copy there is: never."""
    if ahead is None or ahead <= have:
        if cid in _stale_since:
            with _stale_mx:
                _stale_since.pop(cid, None)
        return False
    if _calls.serving_own_copy(cid):
        return True
    if not _calls.newer_copy_possible(cid):
        return False
    now = time.monotonic()
    with _stale_mx:
        mark = _stale_since.get(cid)
        if mark is None or mark[0] != ahead:
            if len(_stale_since) >= 10_000:   # bounded: only calls caught in an outage are ever here
                _stale_since.clear()
            mark = _stale_since[cid] = (ahead, now)
    if now - mark[1] < config.STALE_COPY_WAIT_SECONDS:
        return True
    with _stale_mx:
        _stale_since.pop(cid, None)
    log.warning("Call %s: no newer copy arrived in %.0f s; answering from the shared copy", cid,
                config.STALE_COPY_WAIT_SECONDS)
    return False


def _outage(e: BaseException) -> bool:
    """The database or the shared call state is briefly out of reach: not a bug, and not the caller's fault."""
    return db.is_unavailable(e) or isinstance(e, callstate.Busy)


def _undo_turn(call: Call, before: str) -> None:
    """v1.13.0: a turn stopped half-way by an outage (found by tools/chaos_test.py: during a 10 s PostgreSQL outage
    some calls were moved on by a turn that then failed, so the caller's repeat answered the next question and the
    call ended in a call-back). Put every field back as it was before the turn and answer 503 "try again"; the call
    screen resends the same turn with the same Idempotency-Key, and it runs on the same question."""
    saved = callstate.parse(before).get("call") or {}
    for k in callstate.FIELDS:
        if k in saved:
            setattr(call, k, saved[k])
    log.warning("Call %s: turn undone after an outage; the caller is asked to try again", call.id)


@app.post("/api/calls/{cid}/language")
def call_language(cid: str, body: Lang):
    """The helper's language menu: the call goes on in this language (it never switches by itself)."""
    if body.lang not in P.LANGS:
        raise HTTPException(400, f"lang: must be one of {', '.join(P.LANGS)}")
    _get_call(cid)
    with _lock_for(cid):
        call = _get_call(cid)
        _check_seq(call, body.seq)
        resp = call.set_language(body.lang)
        return _call_response(call, resp)


@app.post("/api/calls/{cid}/hangup")
def call_hangup(cid: str):
    _get_call(cid)
    with _lock_for(cid):
        call = _get_call(cid)
        resp = call.hangup()
        return _call_response(call, resp)


def _save_image(data: bytes, path_no_ext: Path) -> Path:
    path_no_ext.parent.mkdir(parents=True, exist_ok=True)
    try:
        from PIL import Image, ImageOps

        img = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
        img.thumbnail((1600, 1600))
        out = path_no_ext.with_suffix(".jpg")
        img.save(out, "JPEG", quality=85)  # re-encoding drops EXIF/location metadata
        return out
    except Exception:  # noqa: BLE001 - keep the original if Pillow can't read it (e.g. HEIC)
        out = path_no_ext.with_suffix(".bin")
        out.write_bytes(data)
        return out


def _photo_turn(call: Call, data: bytes) -> dict:
    with _lock_for(call.id):
        call = _get_call(call.id)
        if not call.accepts_photo():
            # e.g. before consent or after the receipt: nothing is stored
            return _call_response(call, call.photo_not_now())
        path = _save_image(data, store.media_dir / "calls" / call.id / "jobcard")
        return _call_response(call, call.photo_uploaded(str(path)))


@app.post("/api/calls/{cid}/photo")
async def call_photo(cid: str, file: UploadFile = File(...)):
    call = _get_call(cid)
    data = await file.read()
    if not data or len(data) > MAX_IMAGE:
        raise HTTPException(400, "image missing or too large")
    # in a worker thread: waiting for the call's lock or re-encoding the photo must not stall other callers
    return await run_in_threadpool(_photo_turn, call, data)


@app.get("/api/requests")
def list_requests():
    lines = store.request_lines()
    recs = [view(r, lines.get(r["id"])) for r in store.list_requests()]
    villages: dict[str, dict] = {}
    for r in recs:
        if r["display_status"] == "incomplete":
            continue
        key = r.get("village") or "—"
        v = villages.setdefault(key, {"village": key, "village_roman": r.get("village_roman"), "total": 0,
                                      "waiting": 0, "overdue": 0, "work_given": 0})
        v["total"] += 1
        v[r["display_status"]] = v.get(r["display_status"], 0) + 1
    book = seal.check_chain(store.chain_all())
    return {"requests": recs, "villages": sorted(villages.values(), key=lambda v: (-v["overdue"], -v["total"])),
            "sms": store.list_sms(), "today": now().date().isoformat(),
            "book": {"lines": book["entries"], "ok": book["ok"], "broken_at": book["broken_at"],
                     "head": seal.groups(book["head"] or "")}}


@app.get("/api/requests/{rid}")
def get_request(rid: str):
    rec = store.get_request(rid)
    if not rec:
        raise HTTPException(404, "not found")
    return view(rec)


@app.delete("/api/requests/{rid}")
def delete_request(rid: str):
    if not store.delete_request(rid, by="helper"):
        raise HTTPException(404, "not found")
    return {"deleted": rid}


# v1.7.0: whether the agent's voice is in a recording part. A web call says so itself (the browser's own voice cannot be
# recorded by a web page; Sarvam's voice is mixed in); a phone call's recording holds both sides (Twilio, track "both").
AGENT_VOICE = ("recorded", "partly", "not_recorded")


def _save_audio(rid: str, data: bytes, ctype: str, agent_voice: str | None = None) -> dict:
    if not store.get_request(rid):
        raise HTTPException(404, "not found")
    if ctype not in AUDIO_EXT:
        ctype = "audio/webm"  # only ever serve recordings back as audio
    d = _req_dir(rid)
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"call-{secrets.token_hex(4)}.{AUDIO_EXT[ctype]}"  # a new name each time: nothing is overwritten
    path.write_bytes(data)
    item = {"path": str(path), "type": ctype, "bytes": len(data), "t": now().isoformat(timespec="seconds")}
    if agent_voice in AGENT_VOICE:
        item["agent_voice"] = agent_voice
    rec = store.add_audio(rid, item)
    if rec is None:  # deleted meanwhile
        path.unlink(missing_ok=True)
        raise HTTPException(404, "not found")
    return view(rec)


@app.post("/api/requests/{rid}/audio")
async def upload_audio(rid: str, file: UploadFile = File(...), agent_voice: str = Form("")):
    if not store.get_request(rid):
        raise HTTPException(404, "not found")
    data = await file.read()
    if not data or len(data) > MAX_AUDIO:
        raise HTTPException(400, "audio missing or too large")
    ctype = (file.content_type or "").split(";")[0].strip().lower()
    return await run_in_threadpool(_save_audio, rid, data, ctype, agent_voice.strip() or None)


def _save_stamped(rid: str, data: bytes) -> dict:
    if not store.get_request(rid):
        raise HTTPException(404, "not found")
    path = _save_image(data, _req_dir(rid) / f"stamped-{secrets.token_hex(4)}")
    rec = store.set_stamped(rid, str(path))
    if rec is None:
        path.unlink(missing_ok=True)
        raise HTTPException(404, "not found")
    return view(rec)


@app.post("/api/requests/{rid}/stamped")
async def upload_stamped(rid: str, file: UploadFile = File(...)):
    if not store.get_request(rid):
        raise HTTPException(404, "not found")
    data = await file.read()
    if not data or len(data) > MAX_IMAGE:
        raise HTTPException(400, "image missing or too large")
    return await run_in_threadpool(_save_stamped, rid, data)


@app.get("/api/requests/{rid}/files/{name}")
def get_file(rid: str, name: str):
    rec = store.get_request(rid)
    if not rec:
        raise HTTPException(404, "not found")
    key = {"application.pdf": "application_pdf", "application.png": "application_png",
           "allowance.pdf": "allowance_pdf", "stamped": "stamped_photo", "jobcard": "job_card_photo",
           "application-po.pdf": "po_application_pdf"}.get(name)
    media_type = None
    if key in ("application_pdf", "application_png") and rec.get("application_pending") and not rec.get(key):
        rec = render_application(rid) or rec  # v1.12.0: drawn on first download (PDF_MODE lazy or background)
    if key:
        path = rec.get(key)
    elif name.startswith("letter-") and name.endswith(".pdf"):
        path = (rec.get("letters") or {}).get(name[7:-4])
    elif name.startswith("audio-") and name[6:].isdigit():
        items = rec.get("audio") or []
        i = int(name[6:])
        if i >= len(items):
            raise HTTPException(404, "not found")
        path = items[i]["path"]
        media_type = items[i].get("type") if items[i].get("type") in AUDIO_EXT else "application/octet-stream"
    else:
        raise HTTPException(404, "not found")
    if not path or not Path(path).exists():
        raise HTTPException(404, "not found")
    p = Path(path).resolve()
    if not p.is_relative_to(store.media_dir.resolve()):
        raise HTTPException(403, "forbidden")
    if not media_type:
        media_type = {".pdf": "application/pdf", ".png": "image/png", ".jpg": "image/jpeg"}.get(p.suffix,
                                                                                               "application/octet-stream")
    filename = f"{rid}-{name}" if name.endswith(".pdf") else None
    return FileResponse(str(p), media_type=media_type, filename=filename,
                        content_disposition_type="inline")


@app.get("/api/requests/{rid}/qr.svg")
def receipt_qr(rid: str, request: Request):
    line = _first_line(rid)
    if not line or not store.get_request(rid):
        raise HTTPException(404, "not found")
    import segno

    buf = io.BytesIO()
    segno.make(_verify_base(_origin_of(request)) + _verify_path(rid, line), error="m", micro=False).save(
        buf, kind="svg", scale=5, border=2, dark="#1f2937", xmldecl=False, title=f"{rid}: check this receipt")
    return Response(buf.getvalue(), media_type="image/svg+xml",
                    headers={"Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'"})


@app.post("/api/requests/{rid}/tamper")
def demo_tamper(rid: str):
    """Demo only: change the receipt's dates in the database the way a dishonest edit would (two days later, so
    the 15-day clock moves), so the check page turns red. Press again to put them back."""
    if not config.DEMO_TOOLS:
        raise HTTPException(403, "demo tools are off (DEMO_TOOLS=false)")
    rec = store.get_request(rid)
    if not rec:
        raise HTTPException(404, "not found")
    if not rec.get("seal"):
        raise HTTPException(400, "only receipts made in a call have a fingerprint")
    if rec.get("demo_tampered"):
        changes = dict(rec["demo_tampered"], demo_tampered=None)
    else:
        created = datetime.fromisoformat(rec["created_at"]) + timedelta(days=2)
        due = date.fromisoformat(rec["due_date"]) + timedelta(days=2) if rec.get("due_date") else None
        changes = {"demo_tampered": {"created_at": rec["created_at"], "due_date": rec.get("due_date")},
                   "created_at": created.isoformat(timespec="seconds"), "due_date": due.isoformat() if due else None}
    rec = store.update_request(rid, changes)
    if not rec:
        raise HTTPException(404, "not found")
    return view(rec)


class CardAdd(BaseModel):
    job_card: str = Field(max_length=40)


@app.put("/api/requests/{rid}/card")
def add_card(rid: str, body: CardAdd, request: Request):
    """v1.6.0 item 7: the job card number for a receipt saved while the card was with the mukhiya (or someone else).
    It goes in as a line of its own in the record book: the receipt's sealed fields never change, so its check page
    stays green. The due date is fixed now, counted from the day the worker asked (Sec. 11(1)), and the clocks start."""
    rec = store.get_request(rid)
    if not rec:
        raise HTTPException(404, "not found")
    if rec.get("incomplete_reason") != "card_held":
        raise HTTPException(400, "Only a receipt saved while the job card was with someone else takes a card number "
                                 "later.")
    _not_tampered(rec)
    jc = re.sub(r"\s+", "-", (body.job_card or "").strip().upper()).replace("–", "-").replace("—", "-")
    if not rules.valid_job_card(jc):
        raise HTTPException(400, "job_card: write it as on the card, e.g. BH-05-002-014-001/245")
    asked = date.fromisoformat(rec["created_at"][:10])
    start = rules._d(rec.get("start_date"))
    pause_end = rules._d((rec.get("farm_pause") or {}).get("end"))
    if start and pause_end and start <= pause_end:  # a date kept inside a farm pause: work opens the day after it
        start = pause_end + timedelta(days=1)
    if not start:
        raise HTTPException(400, "This receipt has no start date: finish it with the worker first.")
    added = {"job_card": jc, "on": now().date().isoformat(), "due_date": rules.due_date(asked, start).isoformat()}
    rec = store.update_case(rid, {"card_added": added}, "card_added") or rec
    rec = store.update_request(rid, {"status": "waiting"}) or rec
    # the application again, now with the number (its QR code still checks the same sealed receipt)
    try:
        files = _make_application({**rec, "job_card": jc, "due_date": added["due_date"]}, _origin_of(request))
        rec = store.update_request(rid, files) or rec
    except Exception:  # noqa: BLE001 - the sealed line is what counts; a PDF problem must not lose it
        log.exception("Could not make the application PDF again for %s", rid)
    return view(rec)


class CaseUpdate(BaseModel):
    """What a helper learns later: when the union filed the complaint and its registration number, the date of an
    order on it, the real muster-roll closing date, or that the worker wants calls again."""
    grievance_filed_on: str | None = Field(None, max_length=10)
    grievance_reg_no: str | None = Field(None, max_length=40)
    order_on: str | None = Field(None, max_length=10)
    muster_closed_on: str | None = Field(None, max_length=10)
    unpaid_wages: float | None = Field(None, gt=0, le=1000000, allow_inf_nan=False)
    calls_stopped: bool | None = None
    stamped_on: str | None = Field(None, max_length=10)   # v1.6.0: the date on the office's dated receipt
    refused_on: str | None = Field(None, max_length=10)   # v1.6.0: the panchayat would not take the application
    escalation_sent_on: str | None = Field(None, max_length=10)  # v1.7.0: the district letter was actually sent
    appeal_filed_on: str | None = Field(None, max_length=10)     # v1.7.0: the appeal was filed (30 days to decide)


CASE_DATE_LABEL = {
    "stamped_on": "The stamp date", "refused_on": "The refusal date", "grievance_filed_on": "The complaint date",
    "order_on": "The order date", "muster_closed_on": "The muster-roll closing date",
    "escalation_sent_on": "The date the district letter was sent", "appeal_filed_on": "The appeal filing date",
}


def _case_date(name: str, v: str | None, rec: dict) -> str | None:
    """A date a helper types in. v1.7.0: a refusal says which date, what it was checked against, and why."""
    if not v:
        return None
    try:
        d = date.fromisoformat(v)
    except ValueError:
        raise HTTPException(400, f"{name}: must be a date like 2026-12-28")
    made = date.fromisoformat(rec["created_at"][:10])
    what = CASE_DATE_LABEL.get(name, name)
    if d < made:
        raise HTTPException(400, f"{name}: {what} ({_day(d)}) is before this receipt was made ({_day(made)}). "
                                 f"Enter a date on or after {_day(made)}.")
    if d > made + timedelta(days=400):
        raise HTTPException(400, f"{name}: {what} ({_day(d)}) is more than 400 days after this receipt was made "
                                 f"({_day(made)}).")
    return d.isoformat()


def _not_in_future(name: str, iso: str | None, rec: dict) -> None:
    """An order, a dispatch or a filing can't be dated after today. With DEMO_TOOLS on, a later date is allowed: it
    acts as a demo date, and every letter drafted afterwards is dated on or after it (_letter_as_of)."""
    if not iso or config.DEMO_TOOLS:
        return
    d, today = date.fromisoformat(iso), _app_today(rec)
    if d > today:
        demo = " (the demo date of this receipt's last check-in call)" if _letter_as_of(rec) else ""
        raise HTTPException(400, f"{name}: {CASE_DATE_LABEL.get(name, name)} ({_day(d)}) is after today's date in "
                                 f"the app, {_day(today)}{demo}. Enter the date printed on the paper.")


@app.put("/api/requests/{rid}/case")
def put_case(rid: str, body: CaseUpdate, request: Request):
    rec = store.get_request(rid)
    if not rec:
        raise HTTPException(404, "not found")
    _not_tampered(rec)
    if not rules.has_clock(rec):
        raise HTTPException(400, "incomplete requests have no deadlines")
    case = rec.get("case") or {}
    given = body.model_fields_set
    changes: dict = {}
    if "grievance_filed_on" in given or "grievance_reg_no" in given:
        g = dict(case.get("grievance") or {})
        if "grievance_filed_on" in given:
            filed = _case_date("grievance_filed_on", body.grievance_filed_on, rec)
            if not filed:
                raise HTTPException(400, "grievance_filed_on: enter the date the complaint was submitted")
            g["filed_on"] = filed
            g.setdefault("via", "helper")
        if not g.get("filed_on"):
            raise HTTPException(400, "Enter the date the complaint was submitted first.")
        if "grievance_reg_no" in given:
            g["reg_no"] = _text("grievance_reg_no", body.grievance_reg_no, 40) or None
        changes["grievance"] = g
    if "order_on" in given:
        g = changes.get("grievance") or case.get("grievance")
        if not g:
            raise HTTPException(400, "An order date needs a complaint first.")
        on = _case_date("order_on", body.order_on, rec)
        _not_in_future("order_on", on, rec)
        filed = rules._d(g.get("filed_on"))
        if on and filed and date.fromisoformat(on) < filed:
            raise HTTPException(400, f"order_on: The order date ({_day(date.fromisoformat(on))}) is before the "
                                     f"complaint was submitted ({_day(filed)}).")
        appeal_filed = rules._d((case.get("appeal") or {}).get("filed_on"))
        if on and appeal_filed and appeal_filed < date.fromisoformat(on):
            raise HTTPException(400, f"order_on: The order date ({_day(date.fromisoformat(on))}) is after the appeal "
                                     f"against it was filed ({_day(appeal_filed)}).")
        changes["order"] = {"on": on} if on else None
    if {"muster_closed_on", "unpaid_wages"} & given:
        if rec.get("status") != "work_given":
            raise HTTPException(400, "The muster roll date is for receipts where work was given.")
        changes["wages"] = {}
        if "muster_closed_on" in given:
            changes["wages"]["muster_closed_on"] = _case_date("muster_closed_on", body.muster_closed_on, rec)
        if "unpaid_wages" in given:
            changes["wages"]["unpaid_amount"] = body.unpaid_wages
    if "stamped_on" in given:
        st = _case_date("stamped_on", body.stamped_on, rec)
        changes["application"] = {"stamped_on": st} if st else None
        revised = rules.effective_due({**rec, "case": {**case, "application": changes["application"]}})
        # v1.7.0: with the stamp date taken out, the deadline is provisional again (counted from the call)
        changes["allocation_deadline"] = {"date": revised.isoformat(), "basis": "section_11_later_date_plus_15",
                                          "official_receipt_on": st} if revised and st else None
    if "refused_on" in given:
        on = _case_date("refused_on", body.refused_on, rec)
        changes["refused"] = {"on": on, "via": "helper"} if on else None
    if "escalation_sent_on" in given:  # v1.7.0: "Draft prepared" until the helper records that it was sent
        esc = case.get("escalation") or {}
        if not esc.get("drafted_on"):
            raise HTTPException(400, "Draft the letter to the district first.")
        sent = _case_date("escalation_sent_on", body.escalation_sent_on, rec)
        _not_in_future("escalation_sent_on", sent, rec)
        drafted = rules._d(esc.get("drafted_on"))
        if sent and drafted and date.fromisoformat(sent) < drafted:
            raise HTTPException(400, f"escalation_sent_on: The date the district letter was sent "
                                     f"({_day(date.fromisoformat(sent))}) is before it was drafted ({_day(drafted)}).")
        changes["escalation"] = {"sent_on": sent}
    if "appeal_filed_on" in given:  # v1.7.0: the 30 days to decide an appeal (Sch. I para 28(k)) run from here
        order = rules._d((case.get("order") or {}).get("on"))
        if not order:
            raise HTTPException(400, "Enter the date of the order first.")
        filed = _case_date("appeal_filed_on", body.appeal_filed_on, rec)
        _not_in_future("appeal_filed_on", filed, rec)
        if filed and date.fromisoformat(filed) < order:
            raise HTTPException(400, f"appeal_filed_on: The appeal filing date ({_day(date.fromisoformat(filed))}) "
                                     f"is before the order it challenges ({_day(order)}).")
        changes["appeal"] = {"filed_on": filed}
    if "calls_stopped" in given and body.calls_stopped is not None:
        changes["calls_stopped_on"] = now().date().isoformat() if body.calls_stopped else None
    if not changes:
        raise HTTPException(400, "nothing to change")
    rec = store.update_case(rid, changes, "helper")
    if not rec:
        raise HTTPException(404, "not found")
    if "grievance_reg_no" in given:  # v1.7.0: letters already drafted print the number from now on
        rec = _redraft(rec, ("escalation", "appeal", "ombudsperson"), _origin_of(request)) or rec
    return view(rec)


def _redraft(rec: dict, kinds: tuple, origin: str) -> dict | None:
    """Draft again the letters of these kinds that this receipt already has (e.g. once the registration number is
    in). A letter that can't be drafted now is left as it was."""
    have = [k for k in kinds if k in (rec.get("letters") or {})]
    if not have:
        return None
    files = {}
    for kind in have:
        try:
            files.update(_make_letter(kind, rec, origin, _letter_as_of(rec)))
        except Exception:  # noqa: BLE001 - the saved number is what counts; the old draft stays
            log.exception("Could not draft the %s letter again for %s", kind, rec["id"])
    if not files:
        return None
    return store.update_request(rec["id"], {"letters": {**(rec.get("letters") or {}), **files}})


@app.post("/api/requests/{rid}/letters/{kind}")
def draft_letter(rid: str, kind: str, request: Request):
    """Draft (or draft again, e.g. after the registration number is in) one of the letters for a later deadline."""
    if kind not in letters.KINDS:
        raise HTTPException(404, "not found")
    rec = store.get_request(rid)
    if not rec:
        raise HTTPException(404, "not found")
    case = rec.get("case") or {}
    if kind in ("grievance", "escalation") and not case.get("grievance"):
        raise HTTPException(400, "No complaint has been filed for this receipt yet.")
    if kind == "appeal" and not case.get("order"):
        raise HTTPException(400, "Enter the date of the order first: the 45 days for an appeal run from it.")
    if kind == "wages" and (rec.get("status") != "work_given" or case.get("wages_paid_on")):
        raise HTTPException(400, "Wage claims are for work with an outstanding payment.")
    if kind == "refusal" and not case.get("refused"):
        raise HTTPException(400, "Enter the date the panchayat refused the application first.")
    if kind == "card_return" and rec.get("incomplete_reason") != "card_held":
        raise HTTPException(400, "This letter is for a receipt saved while the job card was with someone else.")
    _not_tampered(rec)
    as_of = _letter_as_of(rec)  # v1.6.1: demo only, after a check-in call that jumped ahead
    day = as_of or now().date()
    order = rules._d((case.get("order") or {}).get("on"))
    if kind == "appeal" and order and order > day:  # v1.7.0: never an appeal dated before the order it challenges
        raise HTTPException(400, f"The order is dated {_day(order)}, but a letter drafted now is dated {_day(day)}. "
                                 f"An appeal can't be dated before the order: check the order date.")
    if kind == "ombudsperson":
        if rec.get("status") == "work_given":
            raise HTTPException(400, "Work was given on this receipt.")
        late = rules.work_late(rec, day)
        if not (late or case.get("grievance") or case.get("refused")):
            raise HTTPException(400, "A letter to the Ombudsperson is for work that is late, refused or already "
                                     "complained of.")
        if not late and not case.get("refused"):  # v1.6.1: nothing may say "no work by" a date still to come
            raise HTTPException(400, "Before the due date, a letter to the Ombudsperson is about a refused "
                                     "application: enter the date the panchayat refused it first.")
    today = day.isoformat()
    if kind == "escalation" and not case.get("escalation"):
        rec = store.update_case(rid, {"escalation": {"drafted_on": today, "to": "district"}}, "escalation") or rec
    if kind == "appeal":
        rec = store.update_case(rid, {"appeal": {"drafted_on": today}}, "appeal") or rec
    if kind == "refusal":  # v1.6.0: the complaint says the application for the block office is attached: make it too
        rec = store.update_case(rid, {"refusal": {"drafted_on": today, "via": "helper"}}, "refusal_drafted") or rec
        rec = store.update_request(rid, _make_application(rec, _origin_of(request), to_po=True)) or rec
    files = _make_letter(kind, rec, _origin_of(request), as_of)
    rec = store.update_request(rid, {"letters": {**(rec.get("letters") or {}), **files}})
    if not rec:
        raise HTTPException(404, "not found")
    return view(rec)


@app.get("/api/book")
def record_book():
    """The whole record book (fingerprints only, no personal data), e.g. for the union to keep a copy."""
    lines = store.chain_all()
    return {"check": seal.check_chain(lines), "lines": lines}


# ---------------------------------------------------------------- the phone line (see phone.py)
# _phone_sids: the phone line's id for a call (CallSid) -> our call id; _phone_meta: our call id -> direction, times,
# outcome (live panel). Both are made with _calls above (callstate.SharedMap: written through to Redis when used).
_dials: list[tuple[float, str]] = []                   # (time, number) of calls the app placed, for the limits
_dials_lock = threading.Lock()
DIALS_PER_HOUR = 30
REDIAL_SECONDS = 90
LIVE_SECONDS = 180  # an ended call stays on the live panel this long


def _xml(body: str) -> Response:
    return Response(body, media_type="application/xml", headers={"Cache-Control": "no-store"})


async def _twilio_form(request: Request) -> list[tuple[str, str]]:
    # parsed by hand so empty values are kept: they are part of the signature
    body = await request.body()
    if len(body) > 64 * 1024:
        raise HTTPException(413, "too large")
    return parse_qsl(body.decode("utf-8", "replace"), keep_blank_values=True)


def _phone_base(request: Request) -> str:
    """The address Twilio reaches this app on, for the absolute URLs in our TwiML (<Play>, recording callbacks): the
    one Twilio's signature proved it used for this very webhook. Otherwise (a helper's request to call out) the
    public address (Settings, then PUBLIC_URL), else the address the request came in on."""
    return getattr(request.state, "twilio_base", None) or _verify_base(_origin_of(request))


def _first_value(request: Request, name: str) -> str:
    return request.headers.get(name, "").split(",")[0].strip()


def _twilio_candidates(request: Request) -> list[tuple[str, str]]:
    """(base, full URL) for every address Twilio may have requested this webhook on, most likely first.

    Twilio signs the exact URL saved for the number (or the action URL in our TwiML), scheme, host, path and query
    included. Behind a tunnel the app itself only sees http://localhost, so the URL is rebuilt from the Host and
    X-Forwarded-Host headers with https and http, and the public address in Settings and in PUBLIC_URL are tried
    too (both: a stale address in Settings must not hide a correct PUBLIC_URL). Trying more addresses lets no one
    else in: a request still needs Twilio's signature, made with the auth token."""
    raw = request.scope.get("raw_path")
    paths = ([raw.decode("latin-1")] if isinstance(raw, (bytes, bytearray)) and raw else []) + [request.url.path]
    qs = request.scope.get("query_string") or b""
    q = qs.decode("utf-8", "replace") if isinstance(qs, (bytes, bytearray)) else str(qs)
    tails = [p + (f"?{q}" if q else "") for p in dict.fromkeys(paths)]
    cf = re.search(r'"scheme"\s*:\s*"(https?)"', request.headers.get("cf-visitor", ""))
    schemes = [s for s in dict.fromkeys([_first_value(request, "x-forwarded-proto").lower(), cf.group(1) if cf else "",
                                         "https", request.url.scheme, "http"]) if s in ("http", "https")]
    bases = [f"{s}://{h}" for h in dict.fromkeys([_first_value(request, "x-forwarded-host"),
                                                 request.headers.get("host", "")]) if h and _HOST_RE.fullmatch(h)
             for s in schemes]
    bases += [store.get_settings().get("public_url") or "", config.PUBLIC_URL]
    return [(b, b + t) for b in dict.fromkeys(x.rstrip("/") for x in bases if x) for t in tails]


_refused: list[float] = []      # when the app last logged a refused webhook in detail (at most 30 an hour)
_verified: set[str] = set()     # addresses already logged as working


def _trial_signer() -> bytes:
    """v1.12.0: derived from the session key in DATA_DIR (the same on every instance that shares the volume), so a
    trial-console Gather answered by another worker or instance still authenticates. Was a per-process random key."""
    return hmac.new(_session_secret(), b"kkr trial-console ticket v1", "sha256").digest()


def _redact_phone_query(url: str) -> str:
    path, _, query = url.partition("?")
    if any(k in ("trial_key", "ticket") for k, _ in parse_qsl(query, keep_blank_values=True)):
        return path + "?[redacted]"
    return url


class _PhoneAccessFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        args = record.args
        if isinstance(args, tuple) and len(args) == 5 and isinstance(args[2], str) and args[2].startswith("/phone/"):
            # Uvicorn's request-target may contain encoded parameter names too.
            record.args = (*args[:2], args[2].partition("?")[0], *args[3:])
        return True


logging.getLogger("uvicorn.access").addFilter(_PhoneAccessFilter())


def _trial_ticket(path: str, cid: str, sid: str) -> str:
    return hmac.new(_trial_signer(), f"{path}|{cid}|{sid}".encode(), "sha256").hexdigest()


def _trial_authenticated(request: Request, fields: dict) -> bool:
    """The trial console may omit Twilio's signature. Authenticate its inbound URL with an independent key,
    and each Gather with a separate, call-bound credential valid only during the trial's ten-minute call."""
    digest = config.PHONE_TRIAL_KEY_SHA256
    if (config.PHONE_TRIAL != "true" or not re.fullmatch(r"[0-9a-f]{64}", digest)
            or not config.PUBLIC_URL.startswith("https://") or not config.TWILIO_ACCOUNT_SID
            or fields.get("AccountSid") != config.TWILIO_ACCOUNT_SID):
        return False
    sid = fields.get("CallSid", "")
    if not re.fullmatch(r"CA[0-9a-fA-F]{32}", sid):
        return False
    path = request.url.path.rstrip("/")
    params = request.query_params
    if path == "/phone/voice":
        key = params.get("trial_key", "")
        return (fields.get("Direction") == "inbound" and bool(key)
                and hmac.compare_digest(hashlib.sha256(key.encode()).hexdigest(), digest))
    if path not in ("/phone/lang", "/phone/turn") or not {"c", "ticket"} <= set(params) <= {"c", "ticket", "s"}:
        return False
    if "s" in params and not re.fullmatch(r"\d{1,4}", params["s"]):  # v1.12.0: the step tag, a small number
        return False
    cid = params["c"]
    with _calls_lock:
        call, meta = _calls.get(cid), _phone_meta.get(cid)
        if (not call or call.phone_sid != sid or call.ended or not meta or not meta.get("trial_gateway")
                or meta.get("ended_at") or time.time() - meta["started"] > 600):
            return False
    return hmac.compare_digest(params["ticket"].encode(), _trial_ticket(path, cid, sid).encode())


def _phone_action(base: str, path: str, call: Call) -> str:
    # v1.12.0: &s= is the step this Gather answers. Twilio signs the whole address, so it cannot be altered, and a
    # webhook that arrives twice for one step (Twilio retrying, a proxy resending) is answered once (_phone_claim).
    url = f"{base}{path}?c={call.id}&s={call.phone_step}"
    with _calls_lock:
        if _phone_meta.get(call.id, {}).get("trial_gateway"):
            return url + "&ticket=" + _trial_ticket(path, call.id, call.phone_sid)
    return url


def _printable(s: str, n: int = 300) -> str:
    """For the log only: no line breaks or other control characters from a request, and not too long."""
    return re.sub(r"[^\x21-\x7e]", "?", _redact_phone_query(s))[:n]


def _log_refused(request: Request, cands: list[tuple[str, str]], pairs: list[tuple[str, str]], header: str) -> None:
    """Enough to tell a wrong URL from a wrong token: whether the signature headers came, which URLs were tried and
    the form's field names. Never the token, phone numbers or any form value."""
    t = time.time()
    _refused[:] = [x for x in _refused if t - x < 3600]
    if len(_refused) >= 30:
        log.warning("Twilio webhook %s refused: bad signature (more details muted for an hour)",
                    _printable(request.url.path, 80))
        return
    _refused.append(t)
    names = sorted({_printable(k, 40) for k, _ in pairs})
    shared_key = bool(request.headers.get("x-twilio-webhooks-signature-settings"))
    log.warning("Twilio webhook refused (403 bad signature): %s %s | signature header present: %s | shared-key "
                "header present: %s | URLs checked (each also with and without :443 / :80): %s | form fields (%d): %s",
                request.method, _printable(request.url.path, 80), "yes" if header else "NO",
                "yes" if shared_key else "no", " , ".join(_printable(u) for _, u in cands[:12]), len(names),
                ", ".join(names[:60]) or "none")
    if not header:
        log.warning("No X-Twilio-Signature header: this request cannot be authenticated by signature. "
                    "For a trial console, check its configured inbound webhook credential.")
    elif shared_key:
        log.warning("Twilio signed this webhook with a webhook shared key, not the auth token. Remove the shared-key "
                    "rule in Twilio (Webhook settings) so Twilio signs with the auth token again.")
    else:
        log.warning("If one of those URLs is exactly the Voice URL saved for the number in Twilio, the token is the "
                    "cause: the app needs the PRIMARY Auth Token of the account that owns the number (Twilio Console > "
                    "Account Info), not a secondary token or an API key secret. Check it without a call: "
                    "docker compose exec app python tools/twilio_check.py")


async def _phone_request(request: Request) -> dict:
    """Prefer Twilio signatures. Only an explicitly configured trial line accepts scoped URL credentials."""
    if not phone.enabled():
        raise HTTPException(404, "not found")
    pairs = await _twilio_form(request)
    cands = _twilio_candidates(request)
    header = request.headers.get("x-twilio-signature", "")
    fields = dict(pairs)
    if not header and _trial_authenticated(request, fields):
        request.state.twilio_base = config.PUBLIC_URL
        request.state.trial_gateway = True
        return fields
    url = phone.signature_match([u for _, u in cands], pairs, header)
    if url is None:
        _log_refused(request, cands, pairs, header)
        raise HTTPException(403, "bad signature")
    base = next(b for b, u in cands if u == url)
    request.state.twilio_base = base
    if base not in _verified and len(_verified) < 50:
        _verified.add(base)
        log.info("Phone line: Twilio's signature checks out for %s", _printable(url))
    # A signed first request can still be followed by an unsigned trial Gather.
    if "trial_key" in request.query_params and _trial_authenticated(request, fields):
        request.state.trial_gateway = True
        request.state.twilio_base = config.PUBLIC_URL
    return fields


def _register_phone(call: Call, sid: str | None, direction: str) -> None:
    if call.id not in _calls:
        metrics.CALLS.inc(channel="phone", kind=call.kind, lang=call.lang)
    with _calls_lock:
        if sid:
            call.phone_sid = sid
        _calls.add(call)
        _phone_meta.setdefault(call.id, {"direction": direction, "started": time.time(), "answered": None,
                                         "ended_at": None, "outcome": None})
        _phone_meta.trim(200)
        if sid:
            _phone_sids[sid] = call.id
            _phone_sids.trim(400)


def _phone_call(cid: str, sid: str | None) -> Call | None:
    """The call a webhook is about. Twilio signs every request, and the call id in the address must also belong to
    the same phone call, so one call's webhooks can never drive another."""
    if not sid:
        return None
    with _calls_lock:
        call = _calls.get(cid or "")
        if not call or call.channel != "phone":
            return None
        if call.phone_sid is None:  # a call we placed, picked up before Twilio's reply to us gave its id
            call.phone_sid = sid
            _phone_sids[sid] = call.id
            _calls.save(call)
        return call if call.phone_sid == sid else None


def _phone_mark(call: Call, **kv) -> None:
    with _calls_lock:
        m = _phone_meta.get(call.id)
        if m is not None:
            for k, v in kv.items():
                if v is not None and not m.get(k):
                    m[k] = v
            _phone_meta.save(call.id)


def _phone_ended(call: Call, outcome: str | None = None) -> None:
    _phone_mark(call, ended_at=time.time(), outcome=outcome)


def _phone_hop(call: Call) -> None:
    """v1.5.0: one more step of Twilio's action/redirect chain for this call. On a trial account Twilio ends the
    call itself when the chain reaches 10 steps, so the step the app allows last (phone.step_limit) takes the
    caller's answer and then ends the call in words (Call.last_step) instead of asking another question."""
    with _calls_lock:
        m = _phone_meta.get(call.id)
        hops = (m.get("hops") or 0) + 1 if m is not None else 0
        if m is not None:
            m["hops"] = hops
            _phone_meta.save(call.id)
    limit = phone.step_limit()
    if limit and hops >= limit:
        call.last_step = True
        _calls.save(call)


def _phone_gone() -> Response:
    return _xml(phone.response(phone.say(phone.HINTS["gone"]["hi"]) + "<Hangup/>"))


def _phone_step(call: Call, fn, *args, **kwargs) -> dict:
    with _lock_for(call.id):
        try:
            return fn(*args, **kwargs)
        except Exception:  # noqa: BLE001 - a bug on our side must not cut the caller off
            log.exception("Phone call %s: turn failed in state %s; asking again", call.id, call.state)
            return call.recover()


PHONE_REPEAT_WAIT = 12.0  # v1.12.0: a repeated webhook waits this long for the first one's answer (Twilio allows 15 s)


def _phone_step_param(s: str) -> int | None:
    return int(s) if re.fullmatch(r"\d{1,4}", s or "") else None


def _phone_key(step: int | None) -> str:
    return "phone:start" if step is None else f"phone:{step}"


def _phone_claim(call: Call, step: int | None) -> tuple[Call, bool]:
    """v1.12.0: take one phone step under the call's lock (shared by all instances with CALL_STATE=redis).
    step None is the call's first webhook (/phone/voice, /phone/out). Returns (call, True) for a step not seen
    before; (call, False) for a repeat: the call is then not advanced again."""
    with _lock_for(call.id):
        cur = _calls.get(call.id) or call
        key = _phone_key(step)
        taken = (cur.idem_key == key
                 or (step is None and (cur.idem_key or "").startswith("phone:"))
                 or (step is not None and step < cur.phone_step))
        if taken:
            return cur, False
        if step is not None and _stale_copy(cur.id, step, cur.phone_step):
            # v1.14.0: Twilio is a step ahead of this instance's copy (Redis away, the call's webhooks spread over
            # instances): hold the line a second and ask again (_phone_hold) rather than answer from an older copy.
            # v1.15.0: the same just after Redis returns, for up to STALE_COPY_WAIT_SECONDS (see _stale_copy)
            metrics.CALLS_REFUSED.inc(reason="stale_copy")
            raise callstate.Busy("This call's latest step is on another server.")
        if step is not None:
            cur.phone_step = step + 1
        cur.idem_key, cur.idem_resp = key, None
        return cur, True


def _phone_remember(call: Call, step: int | None, out: Response) -> None:
    """Keep the TwiML a step answered with, for a repeat of the same webhook."""
    try:
        body = bytes(out.body).decode("utf-8")
        with _lock_for(call.id):
            cur = _calls.get(call.id)
            if cur is not None and cur.idem_key == _phone_key(step):
                cur.idem_resp = {"twiml": body}
    except callstate.Busy:
        log.warning("Phone call %s: could not keep step %s's answer (call busy)", call.id, step)


async def _phone_repeat(request: Request, call: Call, step: int | None) -> Response:
    """A webhook sent again for a step the call already took: the same TwiML again, nothing run twice. If the first
    request is still working on it, wait for its answer; if it never comes (its instance stopped mid-step), ask
    the call's current question again rather than leave the caller in silence."""
    metrics.DUPLICATES.inc(kind="phone_webhook")
    deadline = time.monotonic() + PHONE_REPEAT_WAIT
    cur = call
    while True:
        cur = await run_in_threadpool(_calls.get, call.id) or cur
        cached = cur.idem_resp.get("twiml") if isinstance(cur.idem_resp, dict) else None
        if cached and (cur.idem_key or "").startswith("phone:"):
            return _xml(cached)
        if time.monotonic() > deadline:
            break
        await asyncio.sleep(0.1)
    log.warning("Phone call %s: step %s repeated and its first answer never came; asking again", call.id, step)
    if cur.ended:
        return _phone_gone()
    resp = await run_in_threadpool(_phone_step, cur, cur.recover)
    return await _phone_twiml(cur, resp, _phone_base(request))


def _phone_known(sid: str) -> Call | None:
    """The call this CallSid's first webhook already started, if that webhook could be arriving again: Twilio
    retries within 15 s and before any answer was taken. (Test and replayed ids reused later make a new call.)"""
    with _calls_lock:
        known = _calls.get(_phone_sids.get(sid, ""))
        if known is None or known.ended or known.phone_step != 0:
            return None
        started = (_phone_meta.get(known.id) or {}).get("started") or 0
        return known if time.time() - started < 60 else None


def _phone_hold(request: Request) -> Response:
    """v1.12.0: the call's state is briefly out of reach (Redis away and this instance never served the call, or
    the call busy past LOCK_WAIT): a second of silence, then Twilio asks the same address again, instead of
    Twilio's "an application error has occurred". The address is the one Twilio signed, so the retry is signed too."""
    metrics.FALLBACKS.inc(dependency="call_state", reason="phone_hold")
    q = request.url.query
    again = escape(f"{_phone_base(request)}{request.url.path}" + (f"?{q}" if q else ""), quote=False)
    return _xml(phone.response(f'<Pause length="1"/><Redirect method="POST">{again}</Redirect>'))


def _phone_hangup_once(call: Call) -> None:
    """Close our side of a call once, even if its status webhook arrives twice at two instances."""
    with _lock_for(call.id):
        cur = _calls.get(call.id) or call
        if not cur.ended:
            try:
                cur.hangup()
            except Exception:  # noqa: BLE001
                log.exception("Phone call %s: hangup failed", call.id)


def _first_time(call: Call, field: str, value: str) -> bool:
    """True the first time a value (e.g. a RecordingSid) is seen for this call; a repeated webhook gets False."""
    with _calls_lock:
        m = _phone_meta.get(call.id)
        if m is None or not value:
            return True
        seen = list(m.get(field) or [])
        if value in seen:
            return False
        m[field] = (seen + [value])[-20:]
        _phone_meta.save(call.id)
        return True


def _forget_recording(url: str) -> None:
    """Delete a recording from Twilio without keeping the caller waiting."""
    if url and phone.twilio_url(url) and phone.can_dial():
        tasks.submit(phone.delete_recording, url)  # v1.10.0: an RQ worker with BACKGROUND_JOBS=rq, else a thread


async def _phone_twiml(call: Call, resp: dict, base: str) -> Response:
    _remember_spoken(resp.get("agent"))
    # (text to speak, its language, a Latin-script fallback for Twilio's Hindi voice if Sarvam fails)
    lines = [(m.get("speak") or m.get("text") or "", m.get("lang") or call.lang, m.get("roman") or m.get("en") or "")
             for m in resp.get("agent") or []]
    if call.ended or resp.get("ended"):
        _phone_ended(call)
        return _xml(phone.response(await phone.speak_all(lines, base) + "<Hangup/>"))
    key = phone.hint_for(call.state, call.pending)
    keys_first = call.lang == "od" and key in phone.NUMBER_HINTS and call.failed_here() > 0
    if key and (call.lang != "od" or key == "yes_no" or keys_first):
        lines.append((phone.HINTS[key][call.lang], call.lang, phone.HINTS[key]["hi"]))
    inner = await phone.speak_all(lines, base)
    return _xml(phone.response(phone.listen(inner, _phone_action(base, "/phone/turn", call), call.lang, yes_no=key == "yes_no",
                                            keys_first=keys_first)))


@app.post("/phone/voice")
@app.post("/phone/voice/", include_in_schema=False)  # a Voice URL saved with a slash at the end (was a 405)
async def phone_voice(request: Request, lang: str = ""):
    """Someone called our number. With more than one language on offer, a menu first ("press 1 for Hindi ...").
    A number set up for one language (Voice URL /phone/voice?lang=te) goes straight to the consent question."""
    f = await _phone_request(request)
    if not f.get("CallSid"):
        raise HTTPException(400, "CallSid missing")
    known = _phone_known(f["CallSid"])
    if known is not None:  # v1.12.0: the same call's first webhook again: the same answer, no second call
        return await _phone_repeat(request, known, None)
    number = phone.e164(f.get("From", ""))
    langs = phone.menu_languages()
    caller = phone.pretty(number) if number else f"unknown-{secrets.token_hex(3)}"
    call = Call(services(_origin_of(request)), kind="request", lang=langs[0] if langs else "hi", channel="phone",
                caller_id=caller, returning=_returning_receipt(caller if number else "", "phone"))
    with _calls_lock:  # look again and register in one step: two copies arriving together still make one call
        known = _phone_known(f["CallSid"])
        if known is None:
            try:
                _register_phone(call, f["CallSid"], "in")
            except callstate.Busy:  # v1.11.0: every line busy: say so instead of dropping a call in progress
                return _xml(phone.response(phone.say(phone.HINTS["busy"]["hi"]) + "<Hangup/>"))
    if known is not None:
        return await _phone_repeat(request, known, None)
    if getattr(request.state, "trial_gateway", False):
        _phone_mark(call, trial_gateway=True)
    call, _ = await run_in_threadpool(_phone_claim, call, None)
    out = await _phone_voice(call, _phone_base(request), lang, langs)
    await run_in_threadpool(_phone_remember, call, None, out)
    return out


async def _phone_voice(call: Call, base: str, lang: str, langs: list) -> Response:
    if lang and phone.lang_ok(lang):
        call.lang = lang
    elif len(langs) > 1:
        menu = await phone.speak_all(phone.menu_lines(), base)
        action = escape(_phone_action(base, "/phone/lang", call), quote=True)
        return _xml(phone.response(f'<Gather input="dtmf" numDigits="1" timeout="4" action="{action}" '
                                   f'method="POST" actionOnEmptyResult="true">{menu}</Gather>'))
    resp = await run_in_threadpool(_phone_step, call, call.start)
    return await _phone_twiml(call, resp, base)


@app.post("/phone/lang")
async def phone_lang(request: Request, c: str = "", s: str = ""):
    """The language menu's answer: its key (1 Hindi, 2 Odia ... as the menu said); no key or another key: the
    first language."""
    f = await _phone_request(request)
    step = _phone_step_param(s)
    try:
        call = _phone_call(c, f.get("CallSid"))
        if call is not None and step is not None:
            call, fresh = await run_in_threadpool(_phone_claim, call, step)
            if not fresh:
                return await _phone_repeat(request, call, step)
        out = await _phone_lang(request, f, call)
    except callstate.Busy:
        return _phone_hold(request)
    if call is not None and step is not None:
        await run_in_threadpool(_phone_remember, call, step, out)
    return out


async def _phone_lang(request: Request, f: dict, call: Call | None) -> Response:
    if not call or call.ended:
        return _phone_gone()
    _phone_hop(call)
    if call.transcript:  # asked twice: carry on where the call is
        resp = await run_in_threadpool(_phone_step, call, call.recover)
    else:
        choice = phone.menu_choice(f.get("Digits") or "")
        if choice:
            call.lang = choice
        resp = await run_in_threadpool(_phone_step, call, call.start)
    return await _phone_twiml(call, resp, _phone_base(request))


@app.post("/phone/out")
async def phone_out(request: Request, c: str = ""):
    """A call the app placed was picked up."""
    f = await _phone_request(request)
    call = _phone_call(c, f.get("CallSid"))
    if not call or call.ended or (call.kind == "checkin" and not store.get_request(call.request_id or "")):
        return _phone_gone()
    call, fresh = await run_in_threadpool(_phone_claim, call, None)
    if not fresh:  # v1.12.0: the same pick-up webhook again
        return await _phone_repeat(request, call, None)
    _phone_mark(call, answered=time.time())
    resp = await run_in_threadpool(_phone_step, call, call.recover if call.transcript else call.start)
    out = await _phone_twiml(call, resp, _phone_base(request))
    await run_in_threadpool(_phone_remember, call, None, out)
    return out


async def _phone_heard(url: str, lang: str) -> tuple[str | None, str | None, float | None, bool]:
    """An Odia answer: the short recording on Twilio, transcribed by Sarvam, then deleted from Twilio.
    Returns (text, Sarvam's language, its probability, whether it failed)."""
    try:
        audio = await run_in_threadpool(phone.fetch_recording, url, "wav", 6, 0.5, 3)  # the caller is waiting
        if len(audio) > MAX_STT:
            raise ValueError("answer too long")
        out = await speech.transcribe(audio, "answer.wav", "audio/wav", lang,
                                      timeout=config.PHONE_SARVAM_TIMEOUT_SECONDS * 2)
        text = (out.get("transcript") or "").strip()
        return text or None, out.get("language_code"), out.get("language_probability"), False
    except Exception as e:  # noqa: BLE001 - counts as "not understood": the call asks again
        log.warning("Phone speech-to-text failed: %s", e)
        return None, None, None, True
    finally:
        _forget_recording(url)


@app.post("/phone/turn")
async def phone_turn(request: Request, c: str = "", rec: str = "", silent: str = "", s: str = ""):
    """The caller answered (speech or keys), stayed silent, or (Odia) left a short recording.
    v1.12.0: s is the step the answer belongs to; the same step sent twice is answered once (_phone_claim)."""
    f = await _phone_request(request)
    step = _phone_step_param(s)
    try:
        call = _phone_call(c, f.get("CallSid"))
        if call is not None and step is not None:
            call, fresh = await run_in_threadpool(_phone_claim, call, step)
            if not fresh:  # (a repeat leaves its recording alone: the first request is fetching it)
                return await _phone_repeat(request, call, step)
        out = await _phone_turn(request, f, call, rec, silent)
    except callstate.Busy:
        return _phone_hold(request)
    if call is not None and step is not None:
        await run_in_threadpool(_phone_remember, call, step, out)
    return out


async def _phone_turn(request: Request, f: dict, call: Call | None, rec: str, silent: str) -> Response:
    rec_url = (f.get("RecordingUrl") or "") if rec else ""
    if not call or call.ended:
        _forget_recording(rec_url)
        return _phone_gone()
    _phone_hop(call)
    base = _phone_base(request)
    digits = (f.get("Digits") or "").strip()
    if digits == "hangup":
        _forget_recording(rec_url)
        await run_in_threadpool(_phone_step, call, call.hangup)
        _phone_ended(call, "hung up")
        return _xml(phone.response("<Hangup/>"))
    kw: dict = {}
    text = None
    default_state = rules.default_state_for(call.lang, store.get_settings())  # for a job card typed on the keypad
    if rec:  # Odia: a short recording, or 1 / 2 pressed on a yes/no question to end it
        key = digits.strip("#*")[:1]
        if key and call.state in phone.YES_NO:
            _forget_recording(rec_url)
            text = phone.keypad_text(call.state, call.pending, key, default_state)
            kw["shown"] = f"⌨ {key}"
            if text is None:
                kw["event"] = "unclear"
        elif rec_url and f.get("RecordingDuration") != "0":
            text, stt_lang, prob, failed = await _phone_heard(rec_url, call.lang)
            if text:
                kw.update(stt_lang=stt_lang, stt_prob=prob)
            else:
                # (a failed transcription counts as "not understood": a number is then asked on the keypad first,
                # which needs no speech-to-text at all)
                kw["event"] = "unclear" if failed else "no_speech"
        else:
            _forget_recording(rec_url)
            kw["event"] = "no_speech"
    elif silent:  # the <Redirect> after a <Record> that heard nothing
        kw["event"] = "no_speech"
    elif digits:
        text = phone.keypad_text(call.state, call.pending, digits, default_state)
        kw["shown"] = f"⌨ {digits}"
        if text is None:
            kw["event"] = "unclear"
    elif (f.get("SpeechResult") or "").strip():
        text = f["SpeechResult"].strip()[:2000]
        try:
            kw["confidence"] = float(f.get("Confidence") or 0) or None
        except ValueError:
            pass
    else:
        kw["event"] = "no_speech"
    had_consent = call.consent
    resp = await run_in_threadpool(_phone_step, call, call.turn, text, **kw)
    if resp.get("start_recording") and not had_consent and config.PHONE_RECORD and phone.can_dial() \
            and call.phone_sid:
        tasks.submit(phone.start_recording, call.phone_sid, f"{base}/phone/recording?c={call.id}")
    return await _phone_twiml(call, resp, base)


@app.post("/phone/status")
@app.post("/phone/status/", include_in_schema=False)
async def phone_status(request: Request):
    """Twilio's status callback: the call ended, or a call the app placed was not picked up. Closing our side
    saves the transcript, as hanging up does on the web."""
    f = await _phone_request(request)
    status = f.get("CallStatus") or ""
    if status in ("completed", "busy", "failed", "no-answer", "canceled"):
        with _calls_lock:
            call = _calls.get(_phone_sids.get(f.get("CallSid") or "", ""))
        if call:
            await run_in_threadpool(_phone_hangup_once, call)  # v1.12.0: once, even if this webhook comes twice
            _phone_ended(call, None if status == "completed" else status)
    return Response(status_code=204)


@app.post("/phone/recording")
async def phone_recording(request: Request, c: str = ""):
    """The whole call's recording is ready: keep it with the receipt (fingerprinted in the record book), then
    delete Twilio's copy. A call that made no receipt (or whose data was deleted) keeps nothing."""
    f = await _phone_request(request)
    url = f.get("RecordingUrl") or ""
    if not phone.twilio_url(url):
        return Response(status_code=204)
    if f.get("RecordingStatus") != "completed":
        if f.get("RecordingStatus") in ("failed", "absent"):
            _forget_recording(url)
        return Response(status_code=204)
    call = _phone_call(c, f.get("CallSid"))
    if call and not _first_time(call, "recordings", f.get("RecordingSid") or url):
        metrics.DUPLICATES.inc(kind="phone_webhook")  # v1.12.0: kept already; the first request deletes Twilio's copy
        return Response(status_code=204)
    rid = call.request_id if call else None
    try:
        if rid and store.get_request(rid):
            data = await run_in_threadpool(phone.fetch_recording, url, "mp3", 3, 1.0)
            if not data or len(data) > MAX_AUDIO:
                raise ValueError(f"recording of {len(data)} bytes")
            await run_in_threadpool(_save_audio, rid, data, "audio/mpeg", "recorded")
    except Exception as e:  # noqa: BLE001 - e.g. the receipt was deleted meanwhile
        log.warning("Could not keep the phone recording for %s: %s", rid, e)
    finally:
        _forget_recording(url)
    return Response(status_code=204)


@app.get("/phone/audio/{name}")
def phone_audio(name: str):
    """Sarvam's voice for a line of an Odia call (or Hindi with PHONE_TTS=sarvam), fetched by Twilio's <Play>."""
    data = phone.audio_for(name[:-4]) if phone.enabled() and name.endswith(".wav") else None
    if data is None:
        raise HTTPException(404, "not found")
    return Response(data, media_type="audio/wav", headers={"Cache-Control": "no-store"})


def _need_dial() -> None:
    if not (phone.can_dial() and config.TWILIO_NUMBER):
        raise HTTPException(503, "The phone line is not set up for calling out "
                                 "(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_NUMBER).")


def _dial_base(request: Request) -> str:
    base = _phone_base(request)
    if not base.startswith("https://"):
        raise HTTPException(400, "Set the public https address in Settings first, so the phone line can reach "
                                 "this app.")
    return base


def _dial_guard(to: str) -> None:
    """Only signed-in helpers place calls, and still: at most DIALS_PER_HOUR an hour, and never the same number
    twice within REDIAL_SECONDS (a double click, or two helpers at once)."""
    t = time.time()
    with _dials_lock:
        _dials[:] = [(x, n) for x, n in _dials if t - x < 3600]
        if len(_dials) >= DIALS_PER_HOUR:
            raise HTTPException(429, "Too many calls in the last hour. Try again later.")
        if any(n == to and t - x < REDIAL_SECONDS for x, n in _dials):
            raise HTTPException(429, "This number was called a moment ago.")
        _dials.append((t, to))


def _place_call(call: Call, to: str, base: str) -> dict:
    _register_phone(call, None, "out")
    try:
        sid = phone.dial(to, f"{base}/phone/out?c={call.id}", f"{base}/phone/status")
    except Exception as e:  # noqa: BLE001
        call.ended, call.state = True, "ENDED"
        _calls.save(call)
        _phone_ended(call, "failed")
        raise HTTPException(502, f"The call could not be placed: {e}")
    _register_phone(call, sid, "out")
    return {"call_id": call.id, "sid": sid, "to": phone.pretty(to)}


class PhoneDial(BaseModel):
    phone: str = Field(max_length=40)
    lang: str = "hi"


@app.post("/api/phone/call")
def phone_callback(body: PhoneDial, request: Request):
    """A worker asked to be called back (e.g. gave a missed call to the union): the app calls them. The call is
    the same as calling in, and starts with the consent question."""
    _need_dial()
    to = phone.e164(body.phone)
    if not to:
        raise HTTPException(400, "phone: an Indian mobile number, like +91 98765 43210")
    lang = P.norm_lang(body.lang)
    if not phone.lang_ok(lang):
        raise HTTPException(400, _phone_lang_error(lang))
    base = _dial_base(request)
    _dial_guard(to)
    call = Call(services(_origin_of(request)), kind="request", lang=lang, channel="phone", caller_id=phone.pretty(to))
    return _place_call(call, to, base)


def _phone_lang_error(lang: str) -> str:
    if lang == "od" and "od" in config.PHONE_LANGUAGES:
        return "Odia calls need Sarvam (SARVAM_API_KEY): Twilio has no Odia voice."
    return f"{P.NAMES_EN.get(lang, lang)} is not offered on the phone line (PHONE_LANGUAGES)."


class PhoneCheckin(BaseModel):
    which: str = "due"
    jump: bool = False  # demo only (DEMO_TOOLS): acts as if today were the step's deadline, as on the web


@app.post("/api/requests/{rid}/phone-call")
def phone_checkin(rid: str, body: PhoneCheckin, request: Request):
    """A helper starts a real check-in call to the worker's phone."""
    _need_dial()
    rec = store.get_request(rid)
    if not rec:
        raise HTTPException(404, "not found")
    to = phone.e164(rec.get("phone") or "")
    if rec.get("channel") != "phone" or not to:
        # web-app receipts carry a sample caller ID, which may be someone else's real number: never dial it
        raise HTTPException(400, "Only receipts made on the phone line have the worker's own number.")
    _not_tampered(rec)
    which, as_of = _checkin_plan(rec, body.which, body.jump)
    if not phone.lang_ok(P.norm_lang(rec.get("lang"))):
        raise HTTPException(400, _phone_lang_error(P.norm_lang(rec.get("lang"))))
    base = _dial_base(request)
    _dial_guard(to)
    call = Call(services(_origin_of(request), as_of), kind="checkin", lang=rec.get("lang", "hi"),
                caller_id=rec["phone"], request_id=rid, which=which, channel="phone")
    return {**_place_call(call, to, base), "which": which, "demo_date": as_of.isoformat() if as_of else None}


@app.get("/api/phone/live")
def phone_live():
    """The dashboard's live panel: phone calls now and in the last few minutes, with what was said so far. A call
    that saved nothing (no consent, hung up early, data deleted) shows no words."""
    if not phone.enabled():
        return {"on": False, "calls": []}
    t = time.time()
    with _calls_lock:
        items = [(cid, dict(m), _calls.get(cid)) for cid, m in reversed(_phone_meta.items())]
    out = []
    for cid, m, call in items:
        if call is None or (m["ended_at"] and t - m["ended_at"] > LIVE_SECONDS):
            continue
        ended = call.ended or bool(m["ended_at"])
        hidden = ended and not call.request_id
        words = [] if hidden else [{"who": x["who"], "text": x["text"], "en": x.get("en")}
                                   for x in list(call.transcript)[-40:]]
        out.append({
            "id": cid, "direction": m["direction"], "kind": call.kind, "which": call.which, "lang": call.lang,
            "phone": call.caller_id, "state": call.state, "ended": ended, "outcome": m["outcome"],
            "answered": m["direction"] == "in" or bool(m["answered"]),
            "started": datetime.fromtimestamp(m["started"], TZ).isoformat(timespec="seconds"),
            "request_id": call.request_id, "saved": bool(call.request_id),
            "fields": call.public_fields() if call.kind == "request" and not hidden else None,
            "transcript": words,
        })
        if len(out) >= 6:
            break
    return {"on": True, "calls": out}


# ---------------------------------------------------------------- public receipt check
_checks: dict[str, list[float]] = {}
_checks_lock = threading.Lock()
CHECKS_PER_MINUTE = 60
VERIFY_HEADERS = {
    "Cache-Control": "no-store", "Referrer-Policy": "no-referrer", "X-Robots-Tag": "noindex",
    "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; font-src 'self'; form-action 'self'; "
                               "base-uri 'none'; frame-ancestors 'none'",
}


def _too_many_checks(request: Request) -> bool:
    ip = request.client.host if request.client else "?"
    t = time.time()
    with _checks_lock:
        if len(_checks) > 10000:
            _checks.clear()
        recent = [x for x in _checks.get(ip, []) if x > t - 60]
        busy = len(recent) >= CHECKS_PER_MINUTE
        _checks[ip] = recent if busy else recent + [t]
    return busy


def _check(rid: str, code: str, line: str) -> dict:
    rid = (rid or "").strip().upper()
    if not RECEIPT_RE.fullmatch(rid):
        return {"result": "no_match" if code else "ask", "receipt": "", "checks": [], "facts": None, "code": None}
    n = int(line) if line.isdigit() and len(line) < 10 else None
    return seal.check_receipt(rid, store.get_request(rid), store.chain_for(rid), seal.check_chain(store.chain_all()),
                              code[:200], n, store.media_dir)


def _check_page(request: Request, rid: str, code: str, line: str) -> HTMLResponse:
    if _too_many_checks(request):
        return HTMLResponse(verify_page.render({"result": "too_many", "receipt": ""}), status_code=429,
                            headers=VERIFY_HEADERS)
    res = _check(rid, code, line) if rid.strip() else {"result": "ask", "receipt": ""}
    return HTMLResponse(verify_page.render(res), headers=VERIFY_HEADERS)


@app.get("/v", response_class=HTMLResponse)
def check_form(request: Request, r: str = "", h: str = "", n: str = ""):
    return _check_page(request, r, h, n)


@app.get("/v/{rid}", response_class=HTMLResponse)
def check_receipt(request: Request, rid: str, h: str = "", n: str = ""):
    return _check_page(request, rid, h, n)


@app.get("/api/verify/{rid}")
def check_receipt_json(request: Request, rid: str, h: str = "", n: str = ""):
    if _too_many_checks(request):
        raise HTTPException(429, "too many checks, try again in a minute")
    res = _check(rid, h, n)
    chain = res.pop("chain", None) or {}
    res["book"] = {"lines": chain.get("entries"), "ok": chain.get("ok"), "broken_at": chain.get("broken_at")}
    return res


@app.post("/api/samples")
def add_samples():
    return {"added": load_samples()}


@app.delete("/api/samples")
def remove_samples():
    return {"removed": store.delete_samples()}


@app.get("/api/sms")
def list_sms():
    return store.list_sms()


@app.get("/api/settings")
def get_settings():
    return store.get_settings()


def _text(name: str, v, max_len: int) -> str:
    if v is None:
        return ""
    if not isinstance(v, str) or len(v) > max_len:
        raise HTTPException(400, f"{name}: must be text of at most {max_len} characters")
    return v.strip()


def _mm_dd(state: str, v) -> str:
    try:
        m, d = (int(x) for x in str(v).split("-"))
        date(2024, m, d)  # a leap year, so 02-29 is allowed
    except Exception:  # noqa: BLE001
        raise HTTPException(400, f"{state}: '{v}' is not MM-DD")
    return f"{m:02d}-{d:02d}"


def clean_settings(body: dict) -> dict:
    """Keep only known settings, with the right types, so a bad value can never break a live call."""
    out: dict = {}
    for k in ("caller_id", "helpline"):
        if k in body:
            out[k] = _text(k, body[k], 40)
    if "default_state" in body:
        if body["default_state"] not in STATES:
            raise HTTPException(400, f"default_state: must be one of {', '.join(STATES)}")
        out["default_state"] = body["default_state"]
    if "public_url" in body:
        v = _text("public_url", body["public_url"], 200).rstrip("/")
        if v and not PUBLIC_URL_RE.fullmatch(v):
            raise HTTPException(400, "public_url: must look like https://example.org")
        out["public_url"] = v
    for k in ("union", "block_office"):
        if k in body:
            v = body[k]
            if not isinstance(v, dict):
                raise HTTPException(400, f"{k}: must have a name and a phone")
            out[k] = {"name": _text(f"{k} name", v.get("name"), 80), "phone": _text(f"{k} phone", v.get("phone"), 40)}
    if "helper" in body:  # v1.6.0: said at the end of a call: who has the printed papers, where, when
        v = body["helper"]
        if not isinstance(v, dict):
            raise HTTPException(400, "helper: must have a name, a place and hours")
        out["helper"] = {"name": _text("helper name", v.get("name"), 60), "place": _text("helper place", v.get("place"), 80),
                         "hours": _text("helper hours", v.get("hours"), 60)}
    if "greet_returning" in body:  # v1.6.0: the demo switch for greeting a returning caller by name
        if body["greet_returning"] not in ("phone", "all", "off"):
            raise HTTPException(400, "greet_returning: must be phone, all or off")
        out["greet_returning"] = body["greet_returning"]
    if "grievance_day" in body:  # v1.6.0: Sch. I para 28(a): the weekly grievance day, 0 = Monday
        v = body["grievance_day"]
        if v in (None, ""):
            out["grievance_day"] = None
        elif isinstance(v, bool) or not isinstance(v, int) or not 0 <= v <= 6:
            raise HTTPException(400, "grievance_day: must be a weekday from 0 (Monday) to 6 (Sunday), or empty")
        else:
            out["grievance_day"] = v
    if "wage_rates" in body:
        wr = body["wage_rates"]
        if not isinstance(wr, dict):
            raise HTTPException(400, "wage_rates: must give a daily rate for each state")
        rates = {}
        for state, v in wr.items():
            if state not in STATES:
                raise HTTPException(400, f"wage_rates: unknown state '{state}'")
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 < v <= 5000:
                raise HTTPException(400, f"wage_rates: {state} must be a daily rate in rupees")
            rates[state] = int(v) if float(v).is_integer() else round(float(v), 2)
        out["wage_rates"] = rates
    if "holidays" in body:
        hd = body["holidays"]
        if not isinstance(hd, dict) or not all(isinstance(x, list) for x in hd.values()):
            raise HTTPException(400, "holidays: must list days for each state")
        days: dict[str, list] = {}
        for state, items in hd.items():
            if state not in STATES:
                raise HTTPException(400, f"holidays: unknown state '{state}'")
            if len(items) > 100:
                raise HTTPException(400, f"holidays: at most 100 days for {state}")
            rows = []
            for d in items:
                d = str(d).strip()
                if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d):
                    try:
                        rows.append(date.fromisoformat(d).isoformat())
                    except ValueError:
                        raise HTTPException(400, f"{state}: '{d}' is not a date")
                else:
                    rows.append(_mm_dd(state, d))
            days[state] = sorted(set(rows))
        out["holidays"] = days
    if "pause_windows" in body:
        pw = body["pause_windows"]
        if not isinstance(pw, dict) or not all(isinstance(w, list) for w in pw.values()):
            raise HTTPException(400, "pause_windows: must list windows for each state")
        clean: dict[str, list] = {}
        for state, windows in pw.items():
            if state not in STATES:
                raise HTTPException(400, f"pause_windows: unknown state '{state}'")
            rows = []
            for w in windows:
                if not isinstance(w, dict):
                    raise HTTPException(400, f"{state}: each window needs from, to and label")
                rows.append({"from": _mm_dd(state, w.get("from")), "to": _mm_dd(state, w.get("to")),
                             "label": _text(f"{state} label", w.get("label"), 120)})
            clean[state] = rows
        out["pause_windows"] = clean
    return out


@app.put("/api/settings")
def put_settings(body: dict):
    return store.put_settings(clean_settings(body))


@app.post("/api/settings/reset")
def reset_settings():
    return store.reset_settings()


# ---------------------------------------------------------------- Sarvam speech proxy
@app.post("/api/stt")
async def stt(file: UploadFile = File(...), lang: str = Form("hi")):
    if not speech.enabled():
        return JSONResponse({"error": "sarvam_disabled"}, status_code=503)
    data = await file.read()
    if not data or len(data) > MAX_STT:
        raise HTTPException(400, "audio missing or too large")
    try:
        return await speech.transcribe(data, file.filename or "speech.wav", file.content_type or "audio/wav", lang)
    except speech.SpeechError as e:
        log.warning("%s", e)
        return JSONResponse({"error": "stt_failed", "detail": str(e)[:300]}, status_code=502)


class TTSBody(BaseModel):
    text: str = Field(max_length=2500)
    lang: str = Field("hi", max_length=10)


@app.post("/api/tts")
async def tts(body: TTSBody):
    if not speech.enabled():
        return JSONResponse({"error": "sarvam_disabled"}, status_code=503)
    key = (body.text, body.lang)
    if not await run_in_threadpool(_was_spoken, body.text, body.lang):
        # Only the agent's own lines are voiced, so nobody can spend the Sarvam credits on other text.
        return JSONResponse({"error": "not_an_agent_line"}, status_code=403)
    if key in _tts_cache:
        _tts_cache.move_to_end(key)
        return Response(_tts_cache[key], media_type="audio/wav")
    try:
        audio = await speech.synthesize(body.text, body.lang)
    except speech.SpeechError as e:
        log.warning("%s", e)
        return JSONResponse({"error": "tts_failed", "detail": str(e)[:300]}, status_code=502)
    _tts_cache[key] = audio
    while len(_tts_cache) > 300:
        _tts_cache.popitem(last=False)
    return Response(audio, media_type="audio/wav")


# ---------------------------------------------------------------- web app
if config.FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(config.FRONTEND_DIR), html=True), name="web")
