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


def default_regimen_for_tb_type(tb_type: str) -> Dict[str, str]:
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

    with conn:
        conn.execute(
            """
            INSERT INTO patients (
                id, idempotency_key, hc_code, tb_register_no, age, sex, ketena,
                tb_type, hiv_status, patient_phone, supporter_phone,
                treatment_start_date, mean_ocr_confidence, ocr_edited_by_user,
                ltfu_risk_score, risk_tier, captured_at, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'ACTIVE')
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
