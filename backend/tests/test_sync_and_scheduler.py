import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient

from app import create_app


class TestEnrollmentSyncAndScheduler(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.tmpdir.name) / "test_adhere.db")
        self.sms_db_path = str(Path(self.tmpdir.name) / "test_sms.db")
        self.client = TestClient(create_app(db_path=self.db_path, sms_db_path=self.sms_db_path))

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_high_risk_enrollment_sync_and_idempotency(self):
        payload = {
            "idempotencyKey": "AA-KK-W08:042/26:2026-11-30",
            "hcCode": "AA-KK-W08",
            "tbRegisterNo": "042/26",
            "age": 29,
            "sex": "M",
            "ketena": "Ketena 03",
            "tbType": "DR_TB",
            "hivStatus": "POS",
            "patientPhone": "+251911234567",
            "supporterPhone": "+251912987654",
            "treatmentStartDate": "2026-11-30",
            "meanOcrConfidence": 0.97,
            "lowConfidenceFields": [],
            "ltfuRiskScore": 0.64,
            "riskTier": "HIGH",
            "ocrEditedByUser": False,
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


if __name__ == "__main__":
    unittest.main()
