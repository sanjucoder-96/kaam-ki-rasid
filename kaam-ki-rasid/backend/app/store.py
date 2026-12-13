"""SQLite storage for requests, SMS outbox, settings and the record book of fingerprints (see seal.py),
plus media files on disk."""
from __future__ import annotations

import json
import re
import secrets
import shutil
import threading
from datetime import datetime
from pathlib import Path

from . import db, seal
from .rules import merge_settings


def _local_now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def receipt_number(rid: str | None) -> int:
    """KKR-0012 -> 12 (receipt numbers only go up and are never reused)."""
    m = re.search(r"(\d+)$", rid or "")
    return int(m.group(1)) if m else 0


def receipt_order(rec: dict) -> tuple:
    return (bool(rec.get("sample")), -receipt_number(rec.get("id")), rec.get("id") or "")


class Store:
    def __init__(self, data_dir: Path):
        self.data_dir = Path(data_dir)
        self.media_dir = self.data_dir / "media"
        self.media_dir.mkdir(parents=True, exist_ok=True)
        self.db = db.connect(self.data_dir)  # SQLite file by default; PostgreSQL when DATABASE_URL is set (db.py)
        self.lock = threading.RLock()
        self.clock = _local_now  # the app sets its own clock (time zone, DEMO_TODAY)
        with self.lock, self.db:
            self.db.executescript("""
                CREATE TABLE IF NOT EXISTS requests (
                    id TEXT PRIMARY KEY, created_at TEXT, phone TEXT, status TEXT, sample INTEGER DEFAULT 0,
                    data TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS sms (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, phone TEXT, text TEXT, reason TEXT);
                CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS counters (name TEXT PRIMARY KEY, value INTEGER NOT NULL);
                INSERT OR IGNORE INTO counters(name, value) VALUES ('receipt', 0);
                CREATE TABLE IF NOT EXISTS chain (
                    seq INTEGER PRIMARY KEY, receipt_id TEXT NOT NULL, kind TEXT NOT NULL, ref TEXT NOT NULL,
                    at TEXT NOT NULL, digest TEXT NOT NULL, prev TEXT NOT NULL, hash TEXT NOT NULL);
                CREATE INDEX IF NOT EXISTS chain_receipt ON chain(receipt_id, seq);
                CREATE TABLE IF NOT EXISTS receipt_calls (call_id TEXT PRIMARY KEY, receipt_id TEXT NOT NULL);
            """)

    # ------------------------------------------------------------ requests
    def next_receipt_id(self) -> str:
        """Receipt numbers are never reused, even after a delete."""
        with self.lock, self.db:
            self.db.execute("UPDATE counters SET value = value + 1 WHERE name = 'receipt'")
            n = self.db.execute("SELECT value FROM counters WHERE name = 'receipt'").fetchone()[0]
        return f"KKR-{n:04d}"

    def _insert(self, rec: dict) -> None:
        self.db.execute(
            "INSERT OR REPLACE INTO requests(id, created_at, phone, status, sample, data) VALUES (?,?,?,?,?,?)",
            (rec["id"], rec.get("created_at"), rec.get("phone"), rec.get("status"), int(bool(rec.get("sample"))),
             json.dumps(rec, ensure_ascii=False, default=str)))

    def save_request(self, rec: dict) -> dict:
        """Save as is, with no fingerprint (sample data). Receipts from calls use save_new_receipt."""
        with self.lock, self.db:
            self._insert(rec)
        return rec

    def receipt_for_call(self, call_id: str | None) -> dict | None:
        """v1.11.0: the receipt a call already made, if any (receipt_calls has one row per call)."""
        if not call_id:
            return None
        row = self.db.execute("SELECT receipt_id FROM receipt_calls WHERE call_id = ?", (call_id,)).fetchone()
        return self.get_request(row[0]) if row else None

    def save_new_receipt(self, rec: dict) -> dict:
        """A receipt from a call: saved and written in the record book in one step, with its job card photo.

        v1.11.0: idempotent per call. A call's second attempt (a retried turn, a replayed webhook, a second instance)
        gets the first receipt back and writes nothing: no duplicate receipt and no extra line in the record book.
        The receipt_calls primary key enforces this in the database itself, across instances."""
        call_id = rec.get("call_id")
        with self.lock:
            first = self.receipt_for_call(call_id)
        if first:
            return first
        try:
            return self._save_new_receipt(rec, call_id)
        except Exception as e:  # noqa: BLE001 - only a lost race on receipt_calls is expected here
            if call_id and db.is_unique_violation(e):
                with self.lock:
                    first = self.receipt_for_call(call_id)
                if first:
                    return first
            raise

    def _save_new_receipt(self, rec: dict, call_id: str | None) -> dict:
        rec = seal.as_stored(rec)
        rec["seal"] = {"v": seal.VERSION, "salt": secrets.token_hex(16),
                       "transcript_lines": len(rec.get("transcript") or [])}
        at = rec.get("created_at") or self.clock()
        photo = seal.file_digest(rec.get("job_card_photo"), self.media_dir)
        with self.lock, self.db:
            e = self._append(rec["id"], "request", "", seal.request_digest(rec), at)
            rec["seal"].update({"line": e["seq"], "hash": e["hash"], "at": at})
            if photo:
                self._append(rec["id"], "file", "jobcard", photo, at)
            self._insert(rec)
            if call_id:
                self.db.execute("INSERT INTO receipt_calls(call_id, receipt_id) VALUES (?, ?)", (call_id, rec["id"]))
        return rec

    def add_checkin(self, rid: str, checkin: dict, changes: dict | None = None) -> dict | None:
        """Add a check-in answer (and its new status) in one step, with its own line in the book."""
        checkin = seal.as_stored(checkin)
        with self.lock, self.db:
            rec = self.get_request(rid)
            if rec is None:
                return None
            items = list(rec.get("checkins") or []) + [checkin]
            rec.update(changes or {})
            rec.update({"checkins": items, "updated_at": self.clock()})
            if rec.get("seal"):
                self._append(rid, "checkin", f"checkin-{len(items) - 1}",
                             seal.checkin_digest(rid, checkin, rec["seal"].get("salt")), checkin.get("t") or self.clock())
            self._insert(rec)
        return rec

    def update_case(self, rid: str, changes: dict, event: str) -> dict | None:
        """Change the complaint's dates and steps (rec["case"]). Each change gets a line in the book, so a date
        can be corrected, but never quietly."""
        changes = seal.as_stored(changes)
        with self.lock, self.db:
            rec = self.get_request(rid)
            if rec is None:
                return None
            case = dict(rec.get("case") or {})
            for k, v in changes.items():
                if isinstance(v, dict) and isinstance(case.get(k), dict):
                    case[k] = {**case[k], **v}
                elif v is None:
                    case.pop(k, None)
                else:
                    case[k] = v
            rec.update({"case": case, "updated_at": self.clock()})
            if rec.get("seal"):
                self._append(rid, "case", event, seal.case_digest(rid, case, rec["seal"].get("salt")), self.clock())
            self._insert(rec)
        return rec

    def add_audio(self, rid: str, item: dict) -> dict | None:
        """A call recording: listed on the receipt and, if the receipt is sealed, fingerprinted."""
        digest = seal.file_digest(item.get("path"), self.media_dir)
        with self.lock, self.db:
            rec = self.get_request(rid)
            if rec is None:
                return None
            items = list(rec.get("audio") or []) + [dict(item, sha256=digest)]
            rec.update({"audio": items, "updated_at": self.clock()})
            if rec.get("seal") and digest:
                self._append(rid, "file", f"audio-{len(items) - 1}", digest, item.get("t") or self.clock())
            self._insert(rec)
        return rec

    def set_stamped(self, rid: str, path: str) -> dict | None:
        """The photo of the stamped paper copy. A newer one replaces the older one on the receipt."""
        digest = seal.file_digest(path, self.media_dir)
        at = self.clock()
        with self.lock, self.db:
            rec = self.get_request(rid)
            if rec is None:
                return None
            rec.update({"stamped_photo": str(path), "stamped_at": at, "updated_at": at})
            if rec.get("seal") and digest:
                self._append(rid, "file", "stamped", digest, at)
            self._insert(rec)
        return rec

    def get_request(self, rid: str) -> dict | None:
        with self.lock:
            row = self.db.execute("SELECT data FROM requests WHERE id = ?", (rid,)).fetchone()
        return json.loads(row["data"]) if row else None

    def update_request(self, rid: str, changes: dict) -> dict | None:
        with self.lock:
            rec = self.get_request(rid)
            if rec is None:
                return None
            rec.update(changes)
            rec["updated_at"] = self.clock()
            self.save_request(rec)
            return rec

    def list_requests(self) -> list[dict]:
        """Newest receipt number first, samples last. v1.7.0: never by created_at, which the tamper demo moves
        (a tampered older receipt jumped above newer ones on the dashboard, so the wrong row was easy to open)."""
        with self.lock:
            rows = self.db.execute("SELECT data FROM requests").fetchall()
        return sorted((json.loads(r["data"]) for r in rows), key=receipt_order)

    def _remove_files(self, rec: dict) -> None:
        shutil.rmtree(self.media_dir / rec["id"], ignore_errors=True)
        call_id = rec.get("call_id")
        if call_id:
            shutil.rmtree(self.media_dir / "calls" / call_id, ignore_errors=True)
        for key in ("job_card_photo", "stamped_photo", "application_pdf", "application_png", "allowance_pdf"):
            p = rec.get(key)
            if p and str(p).startswith(str(self.media_dir)):
                Path(p).unlink(missing_ok=True)

    def _mark_deleted(self, rec: dict, by: str) -> None:
        """A deleted receipt keeps a line in the book saying when and how, with no personal data."""
        if rec.get("seal"):
            self._append(rec["id"], "deleted", by, seal.deleted_digest(rec["id"], by), self.clock())

    def delete_request(self, rid: str, by: str = "helper") -> bool:
        with self.lock, self.db:
            rec = self.get_request(rid)
            if not rec:
                return False
            self.db.execute("DELETE FROM requests WHERE id = ?", (rid,))
            self.db.execute("DELETE FROM receipt_calls WHERE receipt_id = ?", (rid,))
            self._mark_deleted(rec, by)
        self._remove_files(rec)
        return True

    def delete_phone_data(self, phone: str) -> int:
        """'mera data hatao': remove every request, file and SMS for this phone number."""
        if not phone:
            return 0
        with self.lock:
            recs = [r for r in self.list_requests() if r.get("phone") == phone]
            with self.db:
                self.db.execute("DELETE FROM requests WHERE phone = ?", (phone,))
                for r in recs:
                    self.db.execute("DELETE FROM receipt_calls WHERE receipt_id = ?", (r["id"],))
                self.db.execute("DELETE FROM sms WHERE phone = ?", (phone,))
                for r in sorted(recs, key=lambda r: r["id"]):
                    self._mark_deleted(r, "worker")
        for r in recs:
            self._remove_files(r)
        return len(recs)

    def delete_samples(self) -> int:
        recs = [r for r in self.list_requests() if r.get("sample")]
        for r in recs:
            self.delete_request(r["id"])
        return len(recs)

    # ------------------------------------------------------------ record book (see seal.py)
    def _append(self, rid: str, kind: str, ref: str, digest: str, at: str) -> dict:
        """Add a line to the book. Call with the lock held, inside a transaction."""
        last = self.db.execute("SELECT seq, hash FROM chain ORDER BY seq DESC LIMIT 1").fetchone()
        e = {"seq": last["seq"] + 1 if last else 1, "receipt_id": rid, "kind": kind, "ref": ref or "", "at": at,
             "digest": digest, "prev": last["hash"] if last else seal.GENESIS}
        e["hash"] = seal.entry_hash(e)
        self.db.execute("INSERT INTO chain(seq, receipt_id, kind, ref, at, digest, prev, hash) VALUES (?,?,?,?,?,?,?,?)",
                        (e["seq"], rid, kind, e["ref"], at, digest, e["prev"], e["hash"]))
        return e

    def chain_for(self, rid: str) -> list[dict]:
        with self.lock:
            rows = self.db.execute("SELECT * FROM chain WHERE receipt_id = ? ORDER BY seq", (rid,)).fetchall()
        return [dict(r) for r in rows]

    def chain_all(self) -> list[dict]:
        with self.lock:
            rows = self.db.execute("SELECT * FROM chain ORDER BY seq").fetchall()
        return [dict(r) for r in rows]

    def request_lines(self) -> dict[str, dict]:
        """receipt id -> its first line in the book, for the dashboard."""
        with self.lock:
            rows = self.db.execute("SELECT * FROM chain WHERE kind = 'request'").fetchall()
        return {r["receipt_id"]: dict(r) for r in rows}

    # ------------------------------------------------------------ sms
    def add_sms(self, phone: str, text: str, reason: str) -> dict:
        now = datetime.now().astimezone().isoformat(timespec="seconds")
        with self.lock, self.db:
            cur = self.db.execute("INSERT INTO sms(created_at, phone, text, reason) VALUES (?,?,?,?)",
                                  (now, phone, text, reason))
        return {"id": cur.lastrowid, "created_at": now, "phone": phone, "text": text, "reason": reason}

    def list_sms(self) -> list[dict]:
        with self.lock:
            rows = self.db.execute("SELECT * FROM sms ORDER BY id DESC LIMIT 50").fetchall()
        return [dict(r) for r in rows]

    # ------------------------------------------------------------ settings
    def get_settings(self) -> dict:
        with self.lock:
            rows = self.db.execute("SELECT key, value FROM settings").fetchall()
        return merge_settings({r["key"]: json.loads(r["value"]) for r in rows})

    def put_settings(self, values: dict) -> dict:
        with self.lock, self.db:
            for k, v in values.items():
                self.db.execute("INSERT OR REPLACE INTO settings(key, value) VALUES (?, ?)",
                                (k, json.dumps(v, ensure_ascii=False)))
        return self.get_settings()

    def reset_settings(self) -> dict:
        """Back to the defaults. The seeded flag stays, so removed sample data does not come back on restart."""
        with self.lock, self.db:
            self.db.execute("DELETE FROM settings WHERE key != 'samples_seeded'")
        return self.get_settings()
