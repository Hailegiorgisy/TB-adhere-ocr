import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient

from app import create_app


<<<<<<< HEAD
class TestEnrollmentSyncAndEscalation(unittest.TestCase):
=======
class TestEnrollmentSyncAndScheduler(unittest.TestCase):
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.tmpdir.name) / "test_adhere.db")
        self.sms_db_path = str(Path(self.tmpdir.name) / "test_sms.db")
<<<<<<< HEAD
        self.api_key = "test-secret-key"
        self.client = TestClient(
            create_app(db_path=self.db_path, sms_db_path=self.sms_db_path, api_key=self.api_key)
        )
        self.headers = {"X-API-Key": self.api_key}
=======
        self.client = TestClient(create_app(db_path=self.db_path, sms_db_path=self.sms_db_path))
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7

    def tearDown(self):
        self.tmpdir.cleanup()

<<<<<<< HEAD
    def test_auth_required_when_api_key_configured(self):
        res = self.client.get("/api/v1/enrollments")
        self.assertEqual(res.status_code, 401)

    def test_three_consecutive_misses_escalates_to_hew_and_supporter(self):
        # Register Ketena 03 HEW with Telegram chat_id
        hew_res = self.client.post(
            "/api/v1/hew",
            json={
                "hcCode": "AA-KK-W08",
                "ketena": "Ketena 03",
                "hewName": "Sister Tigist",
                "hewPhone": "+251911888888",
                "telegramChatId": "tg_hew_ketena03",
            },
            headers=self.headers,
        )
        self.assertEqual(hew_res.status_code, 200)

        payload = {
            "idempotencyKey": "AA-KK-W08:042/26:2026-11-28",
=======
    def test_high_risk_enrollment_sync_and_idempotency(self):
        payload = {
            "idempotencyKey": "AA-KK-W08:042/26:2026-11-30",
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7
            "hcCode": "AA-KK-W08",
            "tbRegisterNo": "042/26",
            "age": 29,
            "sex": "M",
            "ketena": "Ketena 03",
            "tbType": "DR_TB",
            "hivStatus": "POS",
            "patientPhone": "+251911234567",
            "supporterPhone": "+251912987654",
<<<<<<< HEAD
            "treatmentStartDate": "2026-11-28",
=======
            "treatmentStartDate": "2026-11-30",
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7
            "meanOcrConfidence": 0.97,
            "lowConfidenceFields": [],
            "ltfuRiskScore": 0.64,
            "riskTier": "HIGH",
            "ocrEditedByUser": False,
<<<<<<< HEAD
            "capturedAt": "2026-11-28T09:45:00.000Z",
        }
        sync_res = self.client.post(
            "/api/v1/sync/enrollments",
            json=payload,
            headers={**self.headers, "X-Idempotency-Key": payload["idempotencyKey"]},
        )
        self.assertEqual(sync_res.status_code, 201)

        # Day 1 (Nov 28): IVR digit "2" (missed), Day 2 (Nov 29): IVR NO_RESPONSE, Day 3 (Nov 30): no reply
        self.assertEqual(
            self.client.post("/api/v1/webhooks/ivr", json={"patientPhone": "+251911234567", "digit": "2", "date": "2026-11-28"}).status_code,
            200,
        )
        self.assertEqual(
            self.client.post("/api/v1/webhooks/ivr", json={"patientPhone": "+251911234567", "digit": "NO_RESPONSE", "date": "2026-11-29"}).status_code,
            200,
        )

        esc_res = self.client.post("/api/v1/escalations/check?reference_date=2026-11-30", headers=self.headers)
        self.assertEqual(esc_res.status_code, 200)
        body = esc_res.json()
        self.assertEqual(body["escalated_count"], 1)
        self.assertEqual(body["escalations"][0]["consecutive_misses"], 3)
        self.assertTrue(body["escalations"][0]["hew_notified"])

        # Re-running escalation check on same date does not duplicate
        esc_again = self.client.post("/api/v1/escalations/check?reference_date=2026-11-30", headers=self.headers)
        self.assertEqual(esc_again.json()["escalated_count"], 0)

    def test_sms_ussd_and_telegram_confirmations_prevent_escalation(self):
        payload = {
            "idempotencyKey": "AA-KK-W08:050/26:2026-11-28",
            "hcCode": "AA-KK-W08",
            "tbRegisterNo": "050/26",
            "age": 41,
            "sex": "F",
            "ketena": "Ketena 01",
            "tbType": "PTB_POS",
            "hivStatus": "NEG",
            "patientPhone": "+251911555555",
            "supporterPhone": "",
            "treatmentStartDate": "2026-11-28",
            "meanOcrConfidence": 0.96,
            "lowConfidenceFields": [],
            "ltfuRiskScore": 0.14,
            "riskTier": "STANDARD",
            "ocrEditedByUser": False,
            "capturedAt": "2026-11-28T09:45:00.000Z",
        }
        self.assertEqual(
            self.client.post("/api/v1/sync/enrollments", json=payload, headers=self.headers).status_code,
            201,
        )
        # Confirmed via SMS/USSD on Nov 29
        self.assertEqual(
            self.client.post("/api/v1/webhooks/sms-ussd", json={"patientPhone": "+251911555555", "input": "1", "date": "2026-11-29"}).status_code,
            200,
        )
        esc_res = self.client.post("/api/v1/escalations/check?reference_date=2026-11-30", headers=self.headers)
        self.assertEqual(esc_res.json()["escalated_count"], 0)
=======
            "capturedAt": "2026-11-30T09:45:00.000Z",
        }

        res = self.client.post(
            "/api/v1/sync/enrollments",
            json=payload,
            headers={"X-Idempotency-Key": payload["idempotencyKey"]},
        )
        self.assertEqual(res.status_code, 201)
        body = res.json()
        self.assertEqual(body["status"], "synced")
        self.assertEqual(body["risk_tier"], "HIGH")
        # HIGH risk with supporterPhone dispatches both patient + supporter alerts
        self.assertEqual(body["alerts_dispatched"], 2)

        # Duplicate idempotency key returns 409 (handled by offlineSyncQueue.ts)
        dup_res = self.client.post(
            "/api/v1/sync/enrollments",
            json=payload,
            headers={"X-Idempotency-Key": payload["idempotencyKey"]},
        )
        self.assertEqual(dup_res.status_code, 409)

        # Verify persisted enrollment and reminder trigger
        list_res = self.client.get("/api/v1/enrollments")
        self.assertEqual(list_res.status_code, 200)
        self.assertEqual(len(list_res.json()["items"]), 1)

        rem_res = self.client.post("/api/v1/reminders/run")
        self.assertEqual(rem_res.status_code, 200)
        self.assertEqual(rem_res.json()["dispatched_count"], 2)
>>>>>>> e78c74839521ea511647fe6ee85e6c8a248d62e7


if __name__ == "__main__":
    unittest.main()
