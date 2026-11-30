from typing import List, Optional
from fastapi import FastAPI, Header, HTTPException, status
from pydantic import BaseModel

from database.db import init_db, insert_enrollment, list_enrollments, log_reminder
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
    treatmentStartDate: str = ""
    meanOcrConfidence: float = 0.0
    lowConfidenceFields: List[str] = []
    ltfuRiskScore: float = 0.0
    riskTier: str = "STANDARD"
    ocrEditedByUser: bool = False
    capturedAt: str = ""


def create_app(db_path: Optional[str] = None, sms_db_path: str = "/tmp/mock_sms_traffic.db") -> FastAPI:
    app = FastAPI(title="SmartCare Adhere-ET & adhere2Regimen API", version="1.0.0")
    conn = init_db(db_path)
    dispatcher = DryRunMockSMSDispatcher(db_path=sms_db_path)
    scheduler = AdherenceScheduler(gateway=dispatcher)

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "adhere2regimen-sync"}

    @app.post("/api/v1/sync/enrollments", status_code=status.HTTP_201_CREATED)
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

    @app.get("/api/v1/enrollments")
    def get_enrollments():
        return {"items": list_enrollments(conn)}

    @app.post("/api/v1/reminders/run")
    def run_due_reminders():
        enrollments = list_enrollments(conn)
        dispatched = scheduler.process_due_reminders(enrollments)
        return {"dispatched_count": len(dispatched), "results": dispatched}

    return app


app = create_app()
