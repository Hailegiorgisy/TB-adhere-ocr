-- Relational Schema: SmartCare Adhere-ET & adhere2Regimen
CREATE TABLE IF NOT EXISTS patients (
    id TEXT PRIMARY KEY,
    idempotency_key TEXT UNIQUE NOT NULL,
    hc_code TEXT NOT NULL,
    tb_register_no TEXT NOT NULL,
    age INTEGER,
    sex TEXT,
    ketena TEXT NOT NULL,
    tb_type TEXT,
    hiv_status TEXT NOT NULL DEFAULT 'UNKNOWN',
    patient_phone TEXT NOT NULL,
    supporter_phone TEXT,
    treatment_start_date TEXT NOT NULL,
    mean_ocr_confidence REAL NOT NULL DEFAULT 0.0,
    ocr_edited_by_user INTEGER NOT NULL DEFAULT 0,
    ltfu_risk_score REAL NOT NULL DEFAULT 0.0,
    risk_tier TEXT NOT NULL DEFAULT 'STANDARD',
    captured_at TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'ACTIVE'
);

CREATE TABLE IF NOT EXISTS regimens (
    id TEXT PRIMARY KEY,
    patient_id TEXT NOT NULL REFERENCES patients(id),
    regimen_name TEXT NOT NULL,
    dosage_instructions TEXT NOT NULL,
    reminder_time_utc TEXT NOT NULL,
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reminder_logs (
    id TEXT PRIMARY KEY,
    patient_id TEXT NOT NULL REFERENCES patients(id),
    regimen_id TEXT REFERENCES regimens(id),
    dispatched_timestamp TEXT NOT NULL,
    provider_type TEXT NOT NULL,
    recipient_role TEXT NOT NULL DEFAULT 'PATIENT',
    message_body TEXT NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS adherence_confirmations (
    id TEXT PRIMARY KEY,
    patient_id TEXT NOT NULL REFERENCES patients(id),
    confirmation_timestamp TEXT NOT NULL,
    dose_taken INTEGER NOT NULL,
    notes TEXT
);
