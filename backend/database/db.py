import os
import sqlite3
import uuid
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional


DEFAULT_DB_PATH = os.getenv("ADHERE_DB_PATH", str(Path(__file__).resolve().parent / "adhere_et.db"))
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def get_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path or DEFAULT_DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Optional[str] = None) -> sqlite3.Connection:
    conn = get_connection(db_path)
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    conn.executescript(schema_sql)
    conn.commit()
    return conn


<<<<<<< HEAD
def default_regimen_for_tb_type(tb_type: str) -> Dict[str, Any]:
=======
def default_regimen_for_tb_type(tb_type: str) -> Dict[str, str]:
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7
    if tb_type == "DR_TB":
        return {
            "regimen_name": "Bedaquiline + Pretomanid + Linezolid (DR-TB)",
            "dosage_instructions": "Take daily DR-TB regimen as prescribed; report side effects immediately.",
            "duration_days": 180,
        }
    return {
        "regimen_name": "2RHZE / 4RH (Standard First-Line TB)",
        "dosage_instructions": "Take daily fixed-dose combination before breakfast.",
        "duration_days": 180,
    }


def insert_enrollment(conn: sqlite3.Connection, payload: Dict[str, Any]) -> Dict[str, Any]:
    existing = conn.execute(
        "SELECT id FROM patients WHERE idempotency_key = ?",
        (payload["idempotencyKey"],),
    ).fetchone()
    if existing:
        raise ValueError("DUPLICATE_IDEMPOTENCY_KEY")

    patient_id = str(uuid.uuid4())
    regimen_id = str(uuid.uuid4())
    regimen_cfg = default_regimen_for_tb_type(payload.get("tbType", ""))
    start_str = payload.get("treatmentStartDate") or date.today().isoformat()
    try:
        start_dt = date.fromisoformat(start_str[:10])
    except ValueError:
        start_dt = date.today()
    end_str = (start_dt + timedelta(days=int(regimen_cfg["duration_days"]))).isoformat()

<<<<<<< HEAD
    preferred_channel = payload.get("preferredChannel") or (
        "IVR" if payload.get("riskTier") == "HIGH" else "SMS_USSD"
    )

=======
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7
    with conn:
        conn.execute(
            """
            INSERT INTO patients (
                id, idempotency_key, hc_code, tb_register_no, age, sex, ketena,
                tb_type, hiv_status, patient_phone, supporter_phone,
<<<<<<< HEAD
                preferred_channel, preferred_language, telegram_chat_id,
                treatment_start_date, mean_ocr_confidence, ocr_edited_by_user,
                ltfu_risk_score, risk_tier, captured_at, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'ACTIVE')
=======
                treatment_start_date, mean_ocr_confidence, ocr_edited_by_user,
                ltfu_risk_score, risk_tier, captured_at, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'ACTIVE')
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7
            """,
            (
                patient_id,
                payload["idempotencyKey"],
                payload["hcCode"],
                payload["tbRegisterNo"],
                payload.get("age"),
                payload.get("sex", ""),
                payload.get("ketena", "Ketena 01"),
                payload.get("tbType", ""),
                payload.get("hivStatus", "UNKNOWN"),
                payload["patientPhone"],
                payload.get("supporterPhone", ""),
<<<<<<< HEAD
                preferred_channel,
                payload.get("preferredLanguage", "am"),
                payload.get("telegramChatId", ""),
=======
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7
                start_str,
                float(payload.get("meanOcrConfidence", 0.0)),
                1 if payload.get("ocrEditedByUser") else 0,
                float(payload.get("ltfuRiskScore", 0.0)),
                payload.get("riskTier", "STANDARD"),
                payload.get("capturedAt", ""),
            ),
        )
        conn.execute(
            """
            INSERT INTO regimens (
                id, patient_id, regimen_name, dosage_instructions,
                reminder_time_utc, start_date, end_date
            ) VALUES (?, ?, ?, ?, '05:00', ?, ?)
            """,
            (
                regimen_id,
                patient_id,
                regimen_cfg["regimen_name"],
                regimen_cfg["dosage_instructions"],
                start_str,
                end_str,
            ),
        )

    return {"patient_id": patient_id, "regimen_id": regimen_id, "regimen_name": regimen_cfg["regimen_name"]}


def list_enrollments(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    rows = conn.execute(
        """
        SELECT p.*, r.id AS regimen_id, r.regimen_name
        FROM patients p
        LEFT JOIN regimens r ON r.patient_id = p.id
        ORDER BY p.captured_at DESC
        """
    ).fetchall()
    return [dict(r) for r in rows]


<<<<<<< HEAD
def find_patient_by_phone(conn: sqlite3.Connection, phone: str) -> Optional[Dict[str, Any]]:
    row = conn.execute(
        "SELECT * FROM patients WHERE patient_phone = ? AND status = 'ACTIVE' LIMIT 1",
        (phone,),
    ).fetchone()
    return dict(row) if row else None


def find_patient_by_telegram(conn: sqlite3.Connection, chat_id: str) -> Optional[Dict[str, Any]]:
    row = conn.execute(
        "SELECT * FROM patients WHERE telegram_chat_id = ? AND status = 'ACTIVE' LIMIT 1",
        (chat_id,),
    ).fetchone()
    return dict(row) if row else None


def upsert_hew(
    conn: sqlite3.Connection,
    hc_code: str,
    ketena: str,
    hew_name: str,
    hew_phone: str,
    telegram_chat_id: str = "",
) -> str:
    hew_id = str(uuid.uuid4())
    with conn:
        conn.execute(
            """
            INSERT INTO health_extension_workers (id, hc_code, ketena, hew_name, hew_phone, telegram_chat_id)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(hc_code, ketena) DO UPDATE SET
                hew_name = excluded.hew_name,
                hew_phone = excluded.hew_phone,
                telegram_chat_id = excluded.telegram_chat_id
            """,
            (hew_id, hc_code, ketena, hew_name, hew_phone, telegram_chat_id),
        )
    return hew_id


def get_hew_for_patient(conn: sqlite3.Connection, hc_code: str, ketena: str) -> Optional[Dict[str, Any]]:
    row = conn.execute(
        "SELECT * FROM health_extension_workers WHERE hc_code = ? AND ketena = ? LIMIT 1",
        (hc_code, ketena),
    ).fetchone()
    return dict(row) if row else None


def record_confirmation(
    conn: sqlite3.Connection,
    patient_id: str,
    confirmation_date: str,
    timestamp: str,
    channel: str,
    dose_taken: bool,
    notes: str = "",
) -> None:
    with conn:
        conn.execute(
            """
            INSERT INTO adherence_confirmations (
                id, patient_id, confirmation_date, confirmation_timestamp, channel, dose_taken, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(patient_id, confirmation_date) DO UPDATE SET
                confirmation_timestamp = excluded.confirmation_timestamp,
                channel = excluded.channel,
                dose_taken = excluded.dose_taken,
                notes = excluded.notes
            """,
            (str(uuid.uuid4()), patient_id, confirmation_date, timestamp, channel, 1 if dose_taken else 0, notes),
        )


def count_consecutive_misses(
    conn: sqlite3.Connection,
    patient_id: str,
    treatment_start_date: str,
    reference_date: str,
    lookback_days: int = 3,
) -> int:
    ref = date.fromisoformat(reference_date[:10])
    start = date.fromisoformat(treatment_start_date[:10])
    misses = 0
    for offset in range(lookback_days):
        check_day = ref - timedelta(days=offset)
        if check_day < start:
            break
        row = conn.execute(
            "SELECT dose_taken FROM adherence_confirmations WHERE patient_id = ? AND confirmation_date = ?",
            (patient_id, check_day.isoformat()),
        ).fetchone()
        if row is None or row["dose_taken"] == 0:
            misses += 1
        else:
            break
    return misses


def was_escalated_on_date(conn: sqlite3.Connection, patient_id: str, escalation_date: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM escalation_logs WHERE patient_id = ? AND escalation_date = ? LIMIT 1",
        (patient_id, escalation_date),
    ).fetchone()
    return row is not None


def log_escalation(
    conn: sqlite3.Connection,
    patient_id: str,
    escalation_date: str,
    consecutive_misses: int,
    escalated_to_role: str,
    channel: str,
    target_contact: str,
    message_body: str,
) -> None:
    with conn:
        conn.execute(
            """
            INSERT INTO escalation_logs (
                id, patient_id, escalation_date, consecutive_misses,
                escalated_to_role, channel, target_contact, message_body
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(uuid.uuid4()),
                patient_id,
                escalation_date,
                consecutive_misses,
                escalated_to_role,
                channel,
                target_contact,
                message_body,
            ),
        )


=======
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7
def log_reminder(
    conn: sqlite3.Connection,
    patient_id: str,
    regimen_id: Optional[str],
    provider_type: str,
    recipient_role: str,
    message_body: str,
    status: str,
    timestamp: str,
) -> None:
    with conn:
        conn.execute(
            """
            INSERT INTO reminder_logs (
                id, patient_id, regimen_id, dispatched_timestamp,
                provider_type, recipient_role, message_body, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (str(uuid.uuid4()), patient_id, regimen_id, timestamp, provider_type, recipient_role, message_body, status),
        )
<<<<<<< HEAD


def has_reminder_sent_today(conn: sqlite3.Connection, patient_id: str, utc_date_prefix: str) -> bool:
    row = conn.execute(
        """
        SELECT 1 FROM reminder_logs
        WHERE patient_id = ? AND status = 'SENT' AND dispatched_timestamp LIKE ?
        LIMIT 1
        """,
        (patient_id, f"{utc_date_prefix}%"),
    ).fetchone()
    return row is not None
=======
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7
