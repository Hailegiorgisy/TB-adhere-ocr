<<<<<<< HEAD
-- Relational Schema: SmartCare Adhere-ET & adhere2Regimen (3-Channel + 3-Miss Escalation)
=======
-- Relational Schema: SmartCare Adhere-ET & adhere2Regimen
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7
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
<<<<<<< HEAD
    preferred_channel TEXT NOT NULL DEFAULT 'SMS_USSD',
    preferred_language TEXT NOT NULL DEFAULT 'am',
    telegram_chat_id TEXT DEFAULT '',
=======
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7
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
<<<<<<< HEAD
    confirmation_date TEXT NOT NULL,
    confirmation_timestamp TEXT NOT NULL,
    channel TEXT NOT NULL DEFAULT 'SMS_USSD',
    dose_taken INTEGER NOT NULL,
    notes TEXT,
    UNIQUE(patient_id, confirmation_date)
);

CREATE TABLE IF NOT EXISTS health_extension_workers (
    id TEXT PRIMARY KEY,
    hc_code TEXT NOT NULL,
    ketena TEXT NOT NULL,
    hew_name TEXT NOT NULL,
    hew_phone TEXT NOT NULL,
    telegram_chat_id TEXT DEFAULT '',
    UNIQUE(hc_code, ketena)
);

CREATE TABLE IF NOT EXISTS escalation_logs (
    id TEXT PRIMARY KEY,
    patient_id TEXT NOT NULL REFERENCES patients(id),
    escalation_date TEXT NOT NULL,
    consecutive_misses INTEGER NOT NULL,
    escalated_to_role TEXT NOT NULL,
    channel TEXT NOT NULL,
    target_contact TEXT NOT NULL,
    message_body TEXT NOT NULL
=======
    confirmation_timestamp TEXT NOT NULL,
    dose_taken INTEGER NOT NULL,
    notes TEXT
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7
);
