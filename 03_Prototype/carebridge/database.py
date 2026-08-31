"""SQLite persistence for synthetic appointments and IT tickets."""

from __future__ import annotations

from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path
import sqlite3
import uuid


def normalize_phone(phone: str) -> str:
    """Normalize a phone number for exact registry matching."""
    value = phone.strip()
    prefix = "+" if value.startswith("+") else ""
    digits = "".join(character for character in value if character.isdigit())
    if not 8 <= len(digits) <= 15:
        raise ValueError("Phone number must contain between 8 and 15 digits.")
    return prefix + digits


class HospitalDatabase:
    def __init__(self, path: str | Path = "carebridge.db") -> None:
        self.path = str(path)
        self._initialize()

    @contextmanager
    def connection(self):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
            connection.commit()
        finally:
            connection.close()

    def _initialize(self) -> None:
        with self.connection() as db:
            db.executescript(
                """
                CREATE TABLE IF NOT EXISTS slots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    clinic TEXT NOT NULL,
                    doctor TEXT NOT NULL,
                    starts_at TEXT NOT NULL,
                    available INTEGER NOT NULL DEFAULT 1,
                    UNIQUE(clinic, starts_at)
                );
                CREATE TABLE IF NOT EXISTS appointments (
                    reference TEXT PRIMARY KEY,
                    patient_alias TEXT NOT NULL,
                    slot_id INTEGER NOT NULL,
                    status TEXT NOT NULL DEFAULT 'BOOKED',
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(slot_id) REFERENCES slots(id)
                );
                CREATE TABLE IF NOT EXISTS tickets (
                    reference TEXT PRIMARY KEY,
                    staff_alias TEXT NOT NULL,
                    category TEXT NOT NULL,
                    urgency TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'OPEN',
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS chat_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    role_type TEXT NOT NULL,
                    user_alias TEXT NOT NULL,
                    speaker TEXT NOT NULL,
                    message TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS action_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    user_alias TEXT NOT NULL,
                    action_type TEXT NOT NULL,
                    entity_reference TEXT,
                    details TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS doctor_registry (
                    phone TEXT PRIMARY KEY,
                    doctor_name TEXT NOT NULL,
                    active INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS telegram_users (
                    telegram_id INTEGER PRIMARY KEY,
                    phone TEXT NOT NULL,
                    role_type TEXT NOT NULL CHECK(role_type IN ('patient', 'doctor')),
                    user_alias TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            count = db.execute("SELECT COUNT(*) FROM slots").fetchone()[0]
            if count == 0:
                self._seed_slots(db)

    @staticmethod
    def _seed_slots(db: sqlite3.Connection) -> None:
        clinics = (("Cardiology", "Dr. Lim"), ("General Medicine", "Dr. Aisha"), ("Dermatology", "Dr. Tan"))
        start = date.today() + timedelta(days=1)
        rows = []
        for day_offset in range(10):
            day = start + timedelta(days=day_offset)
            if day.weekday() >= 5:
                continue
            for clinic, doctor in clinics:
                for hour in (9, 11, 14):
                    rows.append((clinic, doctor, f"{day.isoformat()} {hour:02d}:00"))
        db.executemany("INSERT INTO slots(clinic, doctor, starts_at) VALUES (?, ?, ?)", rows)

    def available_slots(self, clinic: str | None = None, limit: int = 20) -> list[dict]:
        query = "SELECT id, clinic, doctor, starts_at FROM slots WHERE available = 1"
        params: list[object] = []
        if clinic and clinic != "All":
            query += " AND clinic = ?"
            params.append(clinic)
        query += " ORDER BY starts_at LIMIT ?"
        params.append(limit)
        with self.connection() as db:
            return [dict(row) for row in db.execute(query, params).fetchall()]

    def book(self, patient_alias: str, slot_id: int) -> str:
        alias = patient_alias.strip()
        if not alias:
            raise ValueError("A synthetic patient alias is required.")
        reference = f"APT-{uuid.uuid4().hex[:8].upper()}"
        with self.connection() as db:
            changed = db.execute("UPDATE slots SET available = 0 WHERE id = ? AND available = 1", (slot_id,)).rowcount
            if changed != 1:
                raise ValueError("That slot is no longer available.")
            db.execute("INSERT INTO appointments(reference, patient_alias, slot_id) VALUES (?, ?, ?)", (reference, alias, slot_id))
        return reference

    def cancel(self, reference: str) -> bool:
        with self.connection() as db:
            appointment = db.execute("SELECT slot_id, status FROM appointments WHERE reference = ?", (reference.strip().upper(),)).fetchone()
            if not appointment or appointment["status"] != "BOOKED":
                return False
            db.execute("UPDATE appointments SET status = 'CANCELLED' WHERE reference = ?", (reference.strip().upper(),))
            db.execute("UPDATE slots SET available = 1 WHERE id = ?", (appointment["slot_id"],))
        return True

    def reschedule(self, reference: str, new_slot_id: int) -> bool:
        ref = reference.strip().upper()
        with self.connection() as db:
            appointment = db.execute("SELECT slot_id, status FROM appointments WHERE reference = ?", (ref,)).fetchone()
            if not appointment or appointment["status"] != "BOOKED":
                return False
            changed = db.execute("UPDATE slots SET available = 0 WHERE id = ? AND available = 1", (new_slot_id,)).rowcount
            if changed != 1:
                raise ValueError("The new slot is no longer available.")
            db.execute("UPDATE slots SET available = 1 WHERE id = ?", (appointment["slot_id"],))
            db.execute("UPDATE appointments SET slot_id = ? WHERE reference = ?", (new_slot_id, ref))
        return True

    def create_ticket(self, staff_alias: str, category: str, urgency: str, summary: str) -> str:
        if not staff_alias.strip() or not summary.strip():
            raise ValueError("Staff alias and issue summary are required.")
        reference = f"IT-{uuid.uuid4().hex[:8].upper()}"
        with self.connection() as db:
            db.execute(
                "INSERT INTO tickets(reference, staff_alias, category, urgency, summary) VALUES (?, ?, ?, ?, ?)",
                (reference, staff_alias.strip(), category, urgency, summary.strip()),
            )
        return reference

    def appointments_for_patient(self, patient_alias: str) -> list[dict]:
        with self.connection() as db:
            rows = db.execute(
                """SELECT a.reference, a.patient_alias, a.status, s.clinic, s.doctor, s.starts_at
                   FROM appointments a JOIN slots s ON s.id = a.slot_id
                   WHERE lower(a.patient_alias) = lower(?) ORDER BY s.starts_at""",
                (patient_alias.strip(),),
            ).fetchall()
            return [dict(row) for row in rows]

    def appointments_for_doctor(self, doctor: str) -> list[dict]:
        with self.connection() as db:
            rows = db.execute(
                """SELECT a.reference, a.patient_alias, a.status, s.clinic, s.doctor, s.starts_at
                   FROM appointments a JOIN slots s ON s.id = a.slot_id
                   WHERE lower(s.doctor) LIKE lower(?) AND a.status = 'BOOKED'
                   ORDER BY s.starts_at""",
                (f"%{doctor.strip()}%",),
            ).fetchall()
            return [dict(row) for row in rows]

    def save_message(self, conversation_id: str, role_type: str, user_alias: str, speaker: str, message: str) -> None:
        with self.connection() as db:
            db.execute(
                "INSERT INTO chat_messages(conversation_id, role_type, user_alias, speaker, message) VALUES (?, ?, ?, ?, ?)",
                (conversation_id, role_type, user_alias, speaker, message),
            )

    def log_action(self, conversation_id: str, user_alias: str, action_type: str, entity_reference: str | None, details: str) -> None:
        with self.connection() as db:
            db.execute(
                "INSERT INTO action_log(conversation_id, user_alias, action_type, entity_reference, details) VALUES (?, ?, ?, ?, ?)",
                (conversation_id, user_alias, action_type, entity_reference, details),
            )

    def recent_messages(self, conversation_id: str, limit: int = 50) -> list[dict]:
        with self.connection() as db:
            rows = db.execute(
                "SELECT speaker, message, created_at FROM chat_messages WHERE conversation_id = ? ORDER BY id DESC LIMIT ?",
                (conversation_id, limit),
            ).fetchall()
            return [dict(row) for row in reversed(rows)]

    def recent_actions(self, limit: int = 100) -> list[dict]:
        with self.connection() as db:
            rows = db.execute(
                "SELECT conversation_id, user_alias, action_type, entity_reference, details, created_at FROM action_log ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [dict(row) for row in rows]

    def recent_appointments(self, limit: int = 100) -> list[dict]:
        with self.connection() as db:
            rows = db.execute(
                """SELECT a.reference, a.patient_alias, a.status, s.clinic, s.doctor, s.starts_at, a.created_at
                   FROM appointments a JOIN slots s ON s.id = a.slot_id
                   ORDER BY a.created_at DESC LIMIT ?""",
                (limit,),
            ).fetchall()
            return [dict(row) for row in rows]

    def recent_tickets(self, limit: int = 100) -> list[dict]:
        with self.connection() as db:
            rows = db.execute(
                """SELECT reference, staff_alias, category, urgency, summary, status, created_at
                   FROM tickets ORDER BY created_at DESC LIMIT ?""",
                (limit,),
            ).fetchall()
            return [dict(row) for row in rows]

    def register_doctor(self, phone: str, doctor_name: str) -> str:
        normalized = normalize_phone(phone)
        name = doctor_name.strip()
        if not name:
            raise ValueError("Doctor name is required.")
        with self.connection() as db:
            db.execute(
                """INSERT INTO doctor_registry(phone, doctor_name, active) VALUES (?, ?, 1)
                   ON CONFLICT(phone) DO UPDATE SET doctor_name = excluded.doctor_name, active = 1""",
                (normalized, name),
            )
            db.execute(
                """UPDATE telegram_users SET role_type = 'doctor', user_alias = ?, updated_at = CURRENT_TIMESTAMP
                   WHERE phone = ?""",
                (name, normalized),
            )
        return normalized

    def deactivate_doctor(self, phone: str) -> bool:
        normalized = normalize_phone(phone)
        with self.connection() as db:
            changed = db.execute(
                "UPDATE doctor_registry SET active = 0 WHERE phone = ? AND active = 1", (normalized,)
            ).rowcount
            db.execute(
                """UPDATE telegram_users SET role_type = 'patient', updated_at = CURRENT_TIMESTAMP
                   WHERE phone = ?""",
                (normalized,),
            )
        return changed == 1

    def doctor_by_phone(self, phone: str) -> dict | None:
        normalized = normalize_phone(phone)
        with self.connection() as db:
            row = db.execute(
                "SELECT phone, doctor_name FROM doctor_registry WHERE phone = ? AND active = 1", (normalized,)
            ).fetchone()
            return dict(row) if row else None

    def upsert_telegram_user(self, telegram_id: int, phone: str, fallback_alias: str) -> dict:
        normalized = normalize_phone(phone)
        doctor = self.doctor_by_phone(normalized)
        role = "doctor" if doctor else "patient"
        alias = doctor["doctor_name"] if doctor else fallback_alias.strip() or f"Patient {telegram_id}"
        with self.connection() as db:
            db.execute(
                """INSERT INTO telegram_users(telegram_id, phone, role_type, user_alias)
                   VALUES (?, ?, ?, ?)
                   ON CONFLICT(telegram_id) DO UPDATE SET phone = excluded.phone,
                   role_type = excluded.role_type, user_alias = excluded.user_alias,
                   updated_at = CURRENT_TIMESTAMP""",
                (telegram_id, normalized, role, alias),
            )
        return {"telegram_id": telegram_id, "phone": normalized, "role_type": role, "user_alias": alias}

    def telegram_user(self, telegram_id: int) -> dict | None:
        with self.connection() as db:
            row = db.execute(
                "SELECT telegram_id, phone, role_type, user_alias FROM telegram_users WHERE telegram_id = ?",
                (telegram_id,),
            ).fetchone()
            return dict(row) if row else None
