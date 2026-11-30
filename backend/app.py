<<<<<<< HEAD
import datetime
import os
from typing import Any, Dict, List, Optional
from fastapi import Depends, FastAPI, Header, HTTPException, status
from pydantic import BaseModel

from database.db import (
    count_consecutive_misses,
    find_patient_by_phone,
    find_patient_by_telegram,
    get_hew_for_patient,
    has_reminder_sent_today,
    init_db,
    insert_enrollment,
    list_enrollments,
    log_escalation,
    log_reminder,
    record_confirmation,
    upsert_hew,
    was_escalated_on_date,
)
from gateways.channels import IVRVoiceDispatcher, MultiChannelRouter, TelegramBotDispatcher
=======
from typing import List, Optional
from fastapi import FastAPI, Header, HTTPException, status
from pydantic import BaseModel

from database.db import init_db, insert_enrollment, list_enrollments, log_reminder
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7
from gateways.mock_dispatcher import DryRunMockSMSDispatcher
from services.scheduling_engine import AdherenceScheduler


class EnrollmentSyncPayload(BaseModel):
    idempotencyKey: str
    hcCode: str
    tbRegisterNo: str
    age: Optional[int] = None
    sex: str = ""
    ketena: str = "Ketena 01"
    tbType: str = ""
    hivStatus: str = "UNKNOWN"
    patientPhone: str
    supporterPhone: str = ""
<<<<<<< HEAD
    preferredChannel: Optional[str] = None
    preferredLanguage: str = "am"
    telegramChatId: str = ""
=======
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7
    treatmentStartDate: str = ""
    meanOcrConfidence: float = 0.0
    lowConfidenceFields: List[str] = []
    ltfuRiskScore: float = 0.0
    riskTier: str = "STANDARD"
    ocrEditedByUser: bool = False
    capturedAt: str = ""


<<<<<<< HEAD
class HEWRegisterPayload(BaseModel):
    hcCode: str
    ketena: str
    hewName: str
    hewPhone: str
    telegramChatId: str = ""


class IVRWebhookPayload(BaseModel):
    patientPhone: str
    digit: str  # "1" = dose taken, "2" = did not take / needs help, "NO_RESPONSE"
    date: Optional[str] = None


class SMSUSSDWebhookPayload(BaseModel):
    patientPhone: str
    input: str  # "1" = dose taken, "2" = did not take
    date: Optional[str] = None


class TelegramWebhookPayload(BaseModel):
    chatId: str = ""
    patientPhone: str = ""
    doseTaken: bool
    date: Optional[str] = None


def create_app(
    db_path: Optional[str] = None,
    sms_db_path: str = "/tmp/mock_sms_traffic.db",
    api_key: Optional[str] = None,
) -> FastAPI:
    app = FastAPI(title="SmartCare Adhere-ET & adhere2Regimen API", version="1.1.0")
    conn = init_db(db_path)
    dispatcher = DryRunMockSMSDispatcher(db_path=sms_db_path)
    scheduler = AdherenceScheduler(gateway=dispatcher)
    router = MultiChannelRouter(
        sms_gateway=dispatcher,
        ivr=IVRVoiceDispatcher(),
        telegram=TelegramBotDispatcher(bot_token=os.getenv("TELEGRAM_BOT_TOKEN", "")),
    )
    configured_key = api_key if api_key is not None else os.getenv("ADHERE_API_KEY", "")

    def verify_api_key(x_api_key: Optional[str] = Header(default=None)):
        if configured_key and x_api_key != configured_key:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or missing X-API-Key header.",
            )
=======
def create_app(db_path: Optional[str] = None, sms_db_path: str = "/tmp/mock_sms_traffic.db") -> FastAPI:
    app = FastAPI(title="SmartCare Adhere-ET & adhere2Regimen API", version="1.0.0")
    conn = init_db(db_path)
    dispatcher = DryRunMockSMSDispatcher(db_path=sms_db_path)
    scheduler = AdherenceScheduler(gateway=dispatcher)
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "adhere2regimen-sync"}

<<<<<<< HEAD
    @app.post(
        "/api/v1/sync/enrollments",
        status_code=status.HTTP_201_CREATED,
        dependencies=[Depends(verify_api_key)],
    )
=======
    @app.post("/api/v1/sync/enrollments", status_code=status.HTTP_201_CREATED)
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7
    def sync_enrollment(
        payload: EnrollmentSyncPayload,
        x_idempotency_key: Optional[str] = Header(default=None),
    ):
        data = payload.dict()
        if x_idempotency_key:
            data["idempotencyKey"] = x_idempotency_key

        try:
            created = insert_enrollment(conn, data)
        except ValueError as exc:
            if str(exc) == "DUPLICATE_IDEMPOTENCY_KEY":
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Enrollment already synced for this idempotency key.",
                )
            raise

        alerts = scheduler.dispatch_for_enrollment({**data, "regimen_name": created["regimen_name"]})
        for alert in alerts:
            log_reminder(
                conn=conn,
                patient_id=created["patient_id"],
                regimen_id=created["regimen_id"],
                provider_type=alert["provider"],
                recipient_role=alert["role"],
                message_body=alert["message"],
                status="SENT" if alert["success"] else "FAILED",
                timestamp=alert["timestamp"],
            )

        return {
            "status": "synced",
            "patient_id": created["patient_id"],
            "regimen_id": created["regimen_id"],
            "risk_tier": data["riskTier"],
            "alerts_dispatched": len(alerts),
        }

<<<<<<< HEAD
    @app.get("/api/v1/enrollments", dependencies=[Depends(verify_api_key)])
    def get_enrollments():
        return {"items": list_enrollments(conn)}

    @app.post("/api/v1/hew", dependencies=[Depends(verify_api_key)])
    def register_hew(payload: HEWRegisterPayload):
        hew_id = upsert_hew(
            conn=conn,
            hc_code=payload.hcCode,
            ketena=payload.ketena,
            hew_name=payload.hewName,
            hew_phone=payload.hewPhone,
            telegram_chat_id=payload.telegramChatId,
        )
        return {"status": "saved", "hew_id": hew_id}

    @app.post("/api/v1/webhooks/ivr")
    def webhook_ivr(payload: IVRWebhookPayload):
        patient = find_patient_by_phone(conn, payload.patientPhone)
        if not patient:
            raise HTTPException(status_code=404, detail="Active patient not found")
        conf_date = payload.date or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        dose_taken = payload.digit.strip() == "1"
        record_confirmation(conn, patient["id"], conf_date, now, "IVR", dose_taken, f"digit={payload.digit}")
        return {"status": "recorded", "channel": "IVR", "dose_taken": dose_taken, "date": conf_date}

    @app.post("/api/v1/webhooks/sms-ussd")
    def webhook_sms_ussd(payload: SMSUSSDWebhookPayload):
        patient = find_patient_by_phone(conn, payload.patientPhone)
        if not patient:
            raise HTTPException(status_code=404, detail="Active patient not found")
        conf_date = payload.date or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        dose_taken = payload.input.strip() == "1"
        record_confirmation(conn, patient["id"], conf_date, now, "SMS_USSD", dose_taken, f"input={payload.input}")
        return {"status": "recorded", "channel": "SMS_USSD", "dose_taken": dose_taken, "date": conf_date}

    @app.post("/api/v1/webhooks/telegram")
    def webhook_telegram(payload: TelegramWebhookPayload):
        patient = (
            find_patient_by_telegram(conn, payload.chatId) if payload.chatId else None
        ) or find_patient_by_phone(conn, payload.patientPhone)
        if not patient:
            raise HTTPException(status_code=404, detail="Active patient not found")
        conf_date = payload.date or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        record_confirmation(conn, patient["id"], conf_date, now, "TELEGRAM", payload.doseTaken, "telegram_bot")
        return {"status": "recorded", "channel": "TELEGRAM", "dose_taken": payload.doseTaken, "date": conf_date}

    @app.post("/api/v1/reminders/run", dependencies=[Depends(verify_api_key)])
    def run_due_reminders():
        today_utc = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
        enrollments = list_enrollments(conn)
        due = [e for e in enrollments if not has_reminder_sent_today(conn, e["id"], today_utc)]
        dispatched = scheduler.process_due_reminders(due)
        for item, alert in zip(due, dispatched):
            log_reminder(
                conn=conn,
                patient_id=item["id"],
                regimen_id=item.get("regimen_id"),
                provider_type=alert["provider"],
                recipient_role=alert["role"],
                message_body=alert["message"],
                status="SENT" if alert["success"] else "FAILED",
                timestamp=alert["timestamp"],
            )
        return {"dispatched_count": len(dispatched), "skipped_already_sent": len(enrollments) - len(due)}

    @app.post("/api/v1/escalations/check", dependencies=[Depends(verify_api_key)])
    def check_three_miss_escalations(reference_date: Optional[str] = None):
        ref_date = reference_date or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
        enrollments = list_enrollments(conn)
        escalated: List[Dict[str, Any]] = []

        for p in enrollments:
            if was_escalated_on_date(conn, p["id"], ref_date):
                continue
            misses = count_consecutive_misses(conn, p["id"], p["treatment_start_date"], ref_date, lookback_days=3)
            if misses < 3:
                continue

            msg = (
                f"[TB-Guard 3-Miss Escalation] Patient {p['tb_register_no']} ({p['hc_code']}, {p['ketena']}) "
                f"missed {misses} consecutive doses/check-ins ending {ref_date}. Phone: {p['patient_phone']}."
            )

            if p.get("supporter_phone"):
                sup_res = router.send_escalation(p["supporter_phone"], "", msg)
                log_escalation(conn, p["id"], ref_date, misses, "SUPPORTER", sup_res["channel"], p["supporter_phone"], msg)

            hew = get_hew_for_patient(conn, p["hc_code"], p["ketena"])
            if hew:
                hew_res = router.send_escalation(hew["hew_phone"], hew.get("telegram_chat_id", ""), msg)
                log_escalation(conn, p["id"], ref_date, misses, "HEW", hew_res["channel"], hew_res["target"], msg)

            escalated.append({
                "patient_id": p["id"],
                "tb_register_no": p["tb_register_no"],
                "consecutive_misses": misses,
                "hew_notified": bool(hew),
            })

        return {"reference_date": ref_date, "escalated_count": len(escalated), "escalations": escalated}
=======
    @app.get("/api/v1/enrollments")
    def get_enrollments():
        return {"items": list_enrollments(conn)}

    @app.post("/api/v1/reminders/run")
    def run_due_reminders():
        enrollments = list_enrollments(conn)
        dispatched = scheduler.process_due_reminders(enrollments)
        return {"dispatched_count": len(dispatched), "results": dispatched}
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7

    return app


app = create_app()
