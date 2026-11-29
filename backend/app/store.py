"""SQLite storage for requests, SMS outbox and settings, plus media files on disk."""
from __future__ import annotations

import json
import shutil
import sqlite3
import threading
from datetime import datetime
from pathlib import Path

from .rules import merge_settings


class Store:
    def __init__(self, data_dir: Path):
        self.data_dir = Path(data_dir)
        self.media_dir = self.data_dir / "media"
        self.media_dir.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(self.data_dir / "kaam-ki-rasid.db"), check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.lock = threading.RLock()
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
            """)

    # ------------------------------------------------------------ requests
    def next_receipt_id(self) -> str:
        """Receipt numbers are never reused, even after a delete."""
        with self.lock, self.db:
            self.db.execute("UPDATE counters SET value = value + 1 WHERE name = 'receipt'")
            n = self.db.execute("SELECT value FROM counters WHERE name = 'receipt'").fetchone()[0]
        return f"KKR-{n:04d}"

    def save_request(self, rec: dict) -> None:
        with self.lock, self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO requests(id, created_at, phone, status, sample, data) VALUES (?,?,?,?,?,?)",
                (rec["id"], rec.get("created_at"), rec.get("phone"), rec.get("status"), int(bool(rec.get("sample"))),
                 json.dumps(rec, ensure_ascii=False, default=str)))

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
            rec["updated_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
            self.save_request(rec)
            return rec

    def list_requests(self) -> list[dict]:
        with self.lock:
            rows = self.db.execute("SELECT data FROM requests ORDER BY created_at DESC, id DESC").fetchall()
        return [json.loads(r["data"]) for r in rows]

    def _remove_files(self, rec: dict) -> None:
        shutil.rmtree(self.media_dir / rec["id"], ignore_errors=True)
        call_id = rec.get("call_id")
        if call_id:
            shutil.rmtree(self.media_dir / "calls" / call_id, ignore_errors=True)
        for key in ("job_card_photo", "stamped_photo", "application_pdf", "application_png", "allowance_pdf"):
            p = rec.get(key)
            if p and str(p).startswith(str(self.media_dir)):
                Path(p).unlink(missing_ok=True)

    def delete_request(self, rid: str) -> bool:
        with self.lock, self.db:
            rec = self.get_request(rid)
            if not rec:
                return False
            self.db.execute("DELETE FROM requests WHERE id = ?", (rid,))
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
                self.db.execute("DELETE FROM sms WHERE phone = ?", (phone,))
        for r in recs:
            self._remove_files(r)
        return len(recs)

    def delete_samples(self) -> int:
        recs = [r for r in self.list_requests() if r.get("sample")]
        for r in recs:
            self.delete_request(r["id"])
        return len(recs)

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
        with self.lock, self.db:
            self.db.execute("DELETE FROM settings")
        return self.get_settings()
