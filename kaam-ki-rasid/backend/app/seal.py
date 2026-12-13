"""Receipts anyone can check (tamper-evident, not a legal signature).

When a receipt is made, the app takes a SHA-256 fingerprint of its details and writes it as a new line
in a record book (the `chain` table). Every line's fingerprint also covers the line before it, like the
numbered pages of a bound register. Recordings, the stamped copy, the job card photo and each check-in
answer get lines of their own. So:

* change a receipt, a file or a check-in answer, and its fingerprint no longer matches its line;
* change or remove an older line, and every later line stops matching;
* the worker's paper copy carries their own line's fingerprint (the QR code), so even someone who
  rewrote the whole book could not make an old receipt check out again.

Deleting at the worker's request is allowed and leaves a "deleted" line with no personal data. Each
receipt has a random salt, so after a delete the remaining fingerprint cannot be traced back to anyone.

This shows *whether* something changed, not *who* changed it.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

VERSION = 1
GENESIS = "0" * 64
MIN_CODE = 16    # a typed fingerprint needs at least 16 characters (64 bits)
QR_CODE = 32     # the QR code carries 32 (128 bits)

# The receipt's own details. Status, files and check-ins change later and are checked separately.
SEALED_FIELDS = ("id", "created_at", "phone", "lang", "names", "job_card", "village", "state", "start_date",
                 "days", "due_date", "incomplete_reason")


def canonical(obj) -> bytes:
    """One exact byte form for the same data, whatever the key order."""
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str).encode()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def as_stored(rec: dict) -> dict:
    """The record exactly as the database will give it back, so sealing and checking see the same data."""
    return json.loads(json.dumps(rec, ensure_ascii=False, default=str))


def request_digest(rec: dict) -> str:
    seal = rec.get("seal") or {}
    body = {k: rec.get(k) for k in SEALED_FIELDS}
    body.update({"v": VERSION, "salt": seal.get("salt"),
                 # the words of the request call up to the receipt; later lines (goodbye etc.) are added after
                 "transcript": (rec.get("transcript") or [])[: int(seal.get("transcript_lines") or 0)]})
    return sha256(canonical(body))


def checkin_digest(rid: str, checkin: dict, salt: str | None) -> str:
    return sha256(canonical({"v": VERSION, "receipt": rid, "salt": salt, "checkin": checkin}))


def case_digest(rid: str, case: dict | None, salt: str | None) -> str:
    """The complaint's dates and steps (filed on, registration number, escalation...), as they stand."""
    return sha256(canonical({"v": VERSION, "receipt": rid, "salt": salt, "case": case or {}}))


def deleted_digest(rid: str, by: str) -> str:
    return sha256(canonical({"v": VERSION, "receipt": rid, "deleted_by": by}))


def file_digest(path, root: Path | None = None) -> str | None:
    """SHA-256 of a file, or None if it is missing (or, with root, outside the data folder)."""
    if not path:
        return None
    p = Path(path)
    try:
        if root is not None and not p.resolve().is_relative_to(Path(root).resolve()):
            return None
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return None


def entry_hash(e: dict) -> str:
    return sha256(canonical({"v": VERSION, "seq": e["seq"], "receipt": e["receipt_id"], "kind": e["kind"],
                             "ref": e.get("ref") or "", "at": e["at"], "digest": e["digest"], "prev": e["prev"]}))


def check_chain(entries: list[dict]) -> dict:
    """Walk the whole book from line 1: every line must link to the one before and match its fingerprint."""
    prev = GENESIS
    for i, e in enumerate(entries, start=1):
        if e["seq"] != i or e["prev"] != prev or entry_hash(e) != e["hash"]:
            return {"ok": False, "entries": len(entries), "broken_at": i, "head": None}
        prev = e["hash"]
    return {"ok": True, "entries": len(entries), "broken_at": None, "head": prev if entries else None}


def clean_code(code: str | None) -> str:
    """'AB12 cd34-ef56' -> 'ab12cd34ef56'; anything that is not hex is dropped."""
    return "".join(c for c in (code or "").lower() if c in "0123456789abcdef")


def groups(h: str, n: int = 16) -> str:
    """The first n characters in blocks of four, the way they are printed: 'AB12 CD34 EF56 7890'."""
    h = (h or "")[:n].upper()
    return " ".join(h[i:i + 4] for i in range(0, len(h), 4))


def details_ok(rec: dict, entry: dict | None) -> bool | None:
    """Quick check for the dashboard against the receipt's line in the book. None if it was never sealed."""
    if not entry:
        return None
    return request_digest(rec) == entry["digest"]


def check_receipt(rid: str, rec: dict | None, entries: list[dict], chain: dict, code: str | None,
                  line: int | None, media_root: Path) -> dict:
    """Everything the public check page shows. `entries` are this receipt's lines in the book, `chain` is
    check_chain() over the whole book, `code` the fingerprint from the QR code or typed in, `line` the
    line number printed on the receipt (optional)."""
    code = clean_code(code)
    out = {"receipt": rid, "chain": chain, "checks": [], "facts": None, "deleted": None, "code": code or None,
           "line_asked": line}
    if len(code) < MIN_CODE:
        out["code"] = None
        out["result"] = "ask"
        return out
    first = next((e for e in entries if e["kind"] == "request"), None)
    if not first or not first["hash"].startswith(code):
        if not first and line and line > chain["entries"]:
            out["result"] = "lines_removed"  # the receipt says line N, but the book is now shorter
        else:
            out["result"] = "no_match"
        return out
    out["line"] = first["seq"]
    out["sealed_at"] = first["at"]
    gone = next((e for e in entries if e["kind"] == "deleted"), None)
    if gone:
        out["result"] = "deleted"
        out["deleted"] = {"at": gone["at"], "by": gone.get("ref") or "worker"}
        out["checks"].append({"what": "book", "ok": chain["ok"], "entries": chain["entries"]})
        return out
    if rec is None:
        out["result"] = "missing"  # removed from the database without a line in the book
        return out

    seal = rec.get("seal") or {}
    checks = [{"what": "details", "ok": request_digest(rec) == first["digest"]}]
    for e in entries:
        ref = e.get("ref") or ""
        if e["kind"] == "file" and ref == "jobcard":
            checks.append({"what": "jobcard", "ok": file_digest(rec.get("job_card_photo"), media_root) == e["digest"]})
        elif e["kind"] == "file" and ref.startswith("audio-"):
            items = rec.get("audio") or []
            i = int(ref[6:]) if ref[6:].isdigit() else -1
            path = items[i].get("path") if 0 <= i < len(items) else None
            checks.append({"what": "audio", "n": i + 1, "at": e["at"],
                           "ok": file_digest(path, media_root) == e["digest"]})
        elif e["kind"] == "checkin":
            items = rec.get("checkins") or []
            i = int(ref[8:]) if ref.startswith("checkin-") and ref[8:].isdigit() else -1
            c = items[i] if 0 <= i < len(items) else None
            checks.append({"what": "checkin", "at": (c or {}).get("t") or e["at"], "answer": (c or {}).get("answer"),
                           "which": (c or {}).get("which"), "demo": bool((c or {}).get("demo_date")),
                           "ok": c is not None and checkin_digest(rid, c, seal.get("salt")) == e["digest"]})
    cases = [e for e in entries if e["kind"] == "case"]
    if cases:  # every change to the complaint's dates adds a line; the latest must match what is stored now
        checks.append({"what": "case", "at": cases[-1]["at"], "n": len(cases),
                       "ok": case_digest(rid, rec.get("case"), seal.get("salt")) == cases[-1]["digest"]})
    elif rec.get("case"):
        checks.append({"what": "case", "n": 0, "ok": False})  # complaint data with no line in the book
    stamped = [e for e in entries if e["kind"] == "file" and e.get("ref") == "stamped"]
    if stamped:  # a newer stamped photo replaces the older one: check the latest
        checks.append({"what": "stamped", "at": stamped[-1]["at"],
                       "ok": file_digest(rec.get("stamped_photo"), media_root) == stamped[-1]["digest"]})
    # a check-in in the record with no line in the book was added behind the app's back
    n_sealed = sum(1 for e in entries if e["kind"] == "checkin")
    if len(rec.get("checkins") or []) > n_sealed:
        checks.append({"what": "checkin_extra", "ok": False})
    checks.append({"what": "book", "ok": chain["ok"], "entries": chain["entries"], "broken_at": chain["broken_at"]})
    out["checks"] = checks
    out["result"] = "ok" if all(c["ok"] for c in checks) else "changed"
    out["facts"] = facts(rec)
    return out


def facts(rec: dict) -> dict:
    """What the check page may show: what is printed on the receipt, minus names, phone and village."""
    job = rec.get("job_card") or ""
    return {
        "id": rec.get("id"), "created_at": rec.get("created_at"), "start_date": rec.get("start_date"),
        "days": rec.get("days"), "due_date": rec.get("due_date"), "state": rec.get("state"),
        "people": len(rec.get("names") or []),
        "job_card_end": job[-4:] if len(job) > 4 else None,
        "incomplete": bool(rec.get("incomplete_reason")), "lang": rec.get("lang"),
    }
