"""Kaam Ki Rasid - FastAPI app. Serves the web app and the call API."""
from __future__ import annotations

import io
import logging
import threading
from collections import OrderedDict
from contextlib import asynccontextmanager
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import config, llm, pdfgen, rules, speech
from .dialogue import Call, Services
from .nlu.translit import is_latin, to_roman
from .seed import sample_records
from .store import Store

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logging.getLogger("fontTools").setLevel(logging.WARNING)
log = logging.getLogger("kkr")

TZ = ZoneInfo(config.TIMEZONE)
store = Store(config.DATA_DIR)


@asynccontextmanager
async def lifespan(_app):
    log.info("Data dir: %s", config.DATA_DIR)
    log.info("Voice: %s | Extractor: %s", "Sarvam AI" if speech.enabled() else "browser (no key)",
             config.llm_provider() or "rules (no key)")
    try:
        _seed_once()
    except Exception as e:  # noqa: BLE001
        log.warning("Could not seed sample data: %s", e)
    yield


app = FastAPI(title="Kaam Ki Rasid", version="1.0.0", lifespan=lifespan)

_calls: "OrderedDict[str, Call]" = OrderedDict()
_calls_lock = threading.RLock()
_tts_cache: "OrderedDict[tuple, bytes]" = OrderedDict()

MAX_AUDIO = 25 * 1024 * 1024
MAX_IMAGE = 12 * 1024 * 1024
AUDIO_EXT = {"audio/webm": "webm", "audio/ogg": "ogg", "audio/mp4": "m4a", "audio/mpeg": "mp3", "audio/wav": "wav",
             "audio/x-wav": "wav", "audio/wave": "wav", "video/webm": "webm"}


def now() -> datetime:
    n = datetime.now(TZ)
    if config.DEMO_TODAY:
        try:
            d = date.fromisoformat(config.DEMO_TODAY)
            return n.replace(year=d.year, month=d.month, day=d.day)
        except ValueError:
            pass
    return n


def _req_dir(rid: str) -> Path:
    return store.media_dir / rid


def _make_application(rec: dict) -> dict:
    return pdfgen.make_application(rec, _req_dir(rec["id"]))


def _make_allowance(rec: dict) -> dict:
    return pdfgen.make_allowance(rec, _req_dir(rec["id"]), store.get_settings())


def services() -> Services:
    return Services(
        now=now, settings=store.get_settings, next_receipt_id=store.next_receipt_id, save_request=store.save_request,
        update_request=store.update_request, get_request=store.get_request, delete_phone_data=store.delete_phone_data,
        add_sms=store.add_sms, make_application=_make_application, make_allowance=_make_allowance,
        llm_extract=llm.extract if config.llm_provider() else None)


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


def view(rec: dict) -> dict:
    today = now().date()
    due = date.fromisoformat(rec["due_date"]) if rec.get("due_date") else None
    status = rec.get("status") or "waiting"
    display = "overdue" if (status == "waiting" and due and today > due) else status
    color = {"work_given": "green", "waiting": "amber", "overdue": "red", "incomplete": "grey"}.get(display, "amber")
    rid = rec["id"]
    names = [{"name": n["name"], "rel": n.get("rel"),
              "roman": n["name"] if is_latin(n["name"]) else to_roman(n["name"])} for n in rec.get("names") or []]
    out = {k: v for k, v in rec.items() if k not in (
        "application_pdf", "application_png", "allowance_pdf", "stamped_photo", "job_card_photo", "audio")}
    out.update({
        "names": names,
        "village_roman": (rec["village"] if is_latin(rec["village"]) else to_roman(rec["village"]))
        if rec.get("village") else None,
        "display_status": display,
        "color": color,
        "days_left": (due - today).days if due else None,
        "checkin_before": (due - timedelta(days=5)).isoformat() if due else None,
        "checkin_due": due.isoformat() if due else None,
        "job_card_photo": bool(rec.get("job_card_photo")),
        "urls": {
            "application_pdf": _file_url(rid, "application.pdf") if rec.get("application_pdf") else None,
            "application_png": _file_url(rid, "application.png") if rec.get("application_png") else None,
            "allowance_pdf": _file_url(rid, "allowance.pdf") if rec.get("allowance_pdf") else None,
            "stamped_photo": _file_url(rid, "stamped") if rec.get("stamped_photo") else None,
            "job_card_photo": _file_url(rid, "jobcard") if rec.get("job_card_photo") else None,
            "audio": [_file_url(rid, f"audio-{i}") for i, _ in enumerate(rec.get("audio") or [])],
        },
    })
    return out


def _call_response(call: Call, resp: dict) -> dict:
    if resp.get("receipt"):
        rec = store.get_request(resp["receipt"]["id"])
        resp["receipt"] = view(rec) if rec else None
    if resp.get("allowance") and call.request_id:
        resp["allowance"] = {"url": _file_url(call.request_id, "allowance.pdf")}
    if call.request_id and store.get_request(call.request_id):
        resp["request"] = view(store.get_request(call.request_id))
    return resp


def _get_call(cid: str) -> Call:
    with _calls_lock:
        call = _calls.get(cid)
    if not call:
        raise HTTPException(404, "call not found")
    return call


# ---------------------------------------------------------------- API
@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/api/config")
def get_config():
    return {
        "app": "Kaam Ki Rasid", "version": app.version,
        "voice": "sarvam" if speech.enabled() else "browser",
        "extractor": config.llm_provider() or "rules",
        "today": now().date().isoformat(),
        "demo_today": bool(config.DEMO_TODAY),
        "languages": [{"code": "hi", "label": "हिंदी", "stt": "hi-IN"}, {"code": "od", "label": "ଓଡ଼ିଆ", "stt": "or-IN"}],
        "settings": store.get_settings(),
    }


class StartCall(BaseModel):
    kind: str = "request"
    lang: str = "hi"
    caller_id: str | None = None
    request_id: str | None = None
    which: str | None = None


class Turn(BaseModel):
    transcript: str | None = None
    confidence: float | None = None
    peak: float | None = None
    event: str | None = None
    stt_lang: str | None = None
    stt_prob: float | None = None


class Lang(BaseModel):
    lang: str


@app.post("/api/calls")
def start_call(body: StartCall):
    settings = store.get_settings()
    caller = (body.caller_id or settings.get("caller_id") or "").strip()
    if body.kind == "checkin":
        if not body.request_id or not store.get_request(body.request_id):
            raise HTTPException(404, "request not found")
        rec = store.get_request(body.request_id)
        if rec.get("status") == "incomplete":
            raise HTTPException(400, "incomplete requests have no check-in calls")
        call = Call(services(), kind="checkin", lang=rec.get("lang", "hi"), caller_id=rec.get("phone", ""),
                    request_id=body.request_id, which=body.which if body.which in ("before", "due") else "due")
    else:
        call = Call(services(), kind="request", lang=body.lang if body.lang in ("hi", "od") else "hi",
                    caller_id=caller)
    resp = call.start()
    with _calls_lock:
        _calls[call.id] = call
        while len(_calls) > 200:
            _calls.popitem(last=False)
    return _call_response(call, resp)


@app.post("/api/calls/{cid}/turn")
def call_turn(cid: str, body: Turn):
    call = _get_call(cid)
    with _calls_lock:
        resp = call.turn(body.transcript, confidence=body.confidence, peak=body.peak, event=body.event,
                         stt_lang=body.stt_lang, stt_prob=body.stt_prob)
    return _call_response(call, resp)


@app.post("/api/calls/{cid}/language")
def call_language(cid: str, body: Lang):
    call = _get_call(cid)
    with _calls_lock:
        resp = call.set_language(body.lang)
    return _call_response(call, resp)


@app.post("/api/calls/{cid}/hangup")
def call_hangup(cid: str):
    call = _get_call(cid)
    with _calls_lock:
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


@app.post("/api/calls/{cid}/photo")
async def call_photo(cid: str, file: UploadFile = File(...)):
    call = _get_call(cid)
    data = await file.read()
    if not data or len(data) > MAX_IMAGE:
        raise HTTPException(400, "image missing or too large")
    path = _save_image(data, store.media_dir / "calls" / call.id / "jobcard")
    with _calls_lock:
        resp = call.photo_uploaded(str(path))
    return _call_response(call, resp)


@app.get("/api/requests")
def list_requests():
    recs = [view(r) for r in store.list_requests()]
    villages: dict[str, dict] = {}
    for r in recs:
        if r["display_status"] == "incomplete":
            continue
        key = r.get("village") or "—"
        v = villages.setdefault(key, {"village": key, "village_roman": r.get("village_roman"), "total": 0,
                                      "waiting": 0, "overdue": 0, "work_given": 0})
        v["total"] += 1
        v[r["display_status"]] = v.get(r["display_status"], 0) + 1
    return {"requests": recs, "villages": sorted(villages.values(), key=lambda v: (-v["overdue"], -v["total"])),
            "sms": store.list_sms(), "today": now().date().isoformat()}


@app.get("/api/requests/{rid}")
def get_request(rid: str):
    rec = store.get_request(rid)
    if not rec:
        raise HTTPException(404, "not found")
    return view(rec)


@app.delete("/api/requests/{rid}")
def delete_request(rid: str):
    if not store.delete_request(rid):
        raise HTTPException(404, "not found")
    return {"deleted": rid}


@app.post("/api/requests/{rid}/audio")
async def upload_audio(rid: str, file: UploadFile = File(...)):
    rec = store.get_request(rid)
    if not rec:
        raise HTTPException(404, "not found")
    data = await file.read()
    if not data or len(data) > MAX_AUDIO:
        raise HTTPException(400, "audio missing or too large")
    ctype = (file.content_type or "").split(";")[0].strip().lower()
    ext = AUDIO_EXT.get(ctype, "webm")
    audio = list(rec.get("audio") or [])
    d = _req_dir(rid)
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"call-{len(audio) + 1}.{ext}"
    path.write_bytes(data)
    audio.append({"path": str(path), "type": ctype or "audio/webm", "bytes": len(data),
                  "t": now().isoformat(timespec="seconds")})
    store.update_request(rid, {"audio": audio})
    return view(store.get_request(rid))


@app.post("/api/requests/{rid}/stamped")
async def upload_stamped(rid: str, file: UploadFile = File(...)):
    if not store.get_request(rid):
        raise HTTPException(404, "not found")
    data = await file.read()
    if not data or len(data) > MAX_IMAGE:
        raise HTTPException(400, "image missing or too large")
    path = _save_image(data, _req_dir(rid) / "stamped")
    store.update_request(rid, {"stamped_photo": str(path), "stamped_at": now().isoformat(timespec="seconds")})
    return view(store.get_request(rid))


@app.get("/api/requests/{rid}/files/{name}")
def get_file(rid: str, name: str):
    rec = store.get_request(rid)
    if not rec:
        raise HTTPException(404, "not found")
    key = {"application.pdf": "application_pdf", "application.png": "application_png",
           "allowance.pdf": "allowance_pdf", "stamped": "stamped_photo", "jobcard": "job_card_photo"}.get(name)
    media_type = None
    if key:
        path = rec.get(key)
    elif name.startswith("audio-") and name[6:].isdigit():
        items = rec.get("audio") or []
        i = int(name[6:])
        if i >= len(items):
            raise HTTPException(404, "not found")
        path, media_type = items[i]["path"], items[i].get("type")
    else:
        raise HTTPException(404, "not found")
    if not path or not Path(path).exists():
        raise HTTPException(404, "not found")
    p = Path(path).resolve()
    if not str(p).startswith(str(store.media_dir.resolve())):
        raise HTTPException(403, "forbidden")
    if not media_type:
        media_type = {".pdf": "application/pdf", ".png": "image/png", ".jpg": "image/jpeg"}.get(p.suffix,
                                                                                               "application/octet-stream")
    filename = f"{rid}-{name}" if name.endswith(".pdf") else None
    return FileResponse(str(p), media_type=media_type, filename=filename,
                        content_disposition_type="inline")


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


@app.put("/api/settings")
def put_settings(body: dict):
    allowed = {"default_state", "caller_id", "helpline", "union", "block_office", "pause_windows"}
    values = {k: v for k, v in body.items() if k in allowed}
    for state, windows in (values.get("pause_windows") or {}).items():
        for w in windows:
            for k in ("from", "to"):
                try:
                    m, d = (int(x) for x in str(w[k]).split("-"))
                    date(2024, m, d)
                except Exception:  # noqa: BLE001
                    raise HTTPException(400, f"{state}: '{w.get(k)}' is not MM-DD")
    return store.put_settings(values)


@app.post("/api/settings/reset")
def reset_settings():
    return store.reset_settings()


# ---------------------------------------------------------------- Sarvam speech proxy
@app.post("/api/stt")
async def stt(file: UploadFile = File(...), lang: str = Form("hi")):
    if not speech.enabled():
        return JSONResponse({"error": "sarvam_disabled"}, status_code=503)
    data = await file.read()
    if not data or len(data) > MAX_AUDIO:
        raise HTTPException(400, "audio missing or too large")
    try:
        return await speech.transcribe(data, file.filename or "speech.wav", file.content_type or "audio/wav", lang)
    except speech.SpeechError as e:
        log.warning("%s", e)
        return JSONResponse({"error": "stt_failed", "detail": str(e)[:300]}, status_code=502)


class TTSBody(BaseModel):
    text: str
    lang: str = "hi"


@app.post("/api/tts")
async def tts(body: TTSBody):
    if not speech.enabled():
        return JSONResponse({"error": "sarvam_disabled"}, status_code=503)
    key = (body.text, body.lang)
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
