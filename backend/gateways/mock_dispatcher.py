import datetime
import sqlite3
from .base import SMSGateway


class DryRunMockSMSDispatcher(SMSGateway):
    """
    Simulation dispatcher recording outbound SMS traffic to SQLite.
    Permits full end-to-end testing without telecom costs or live credentials.
    """

    def __init__(self, db_path: str = "/tmp/mock_sms_traffic.db"):
        self.db_path = db_path
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._init_db()

    def _init_db(self):
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS mock_sms (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    recipient VARCHAR(20),
                    body TEXT,
                    timestamp TIMESTAMP,
                    status VARCHAR(20)
                )
                """
            )

    def send_sms(self, to_phone: str, message: str) -> dict:
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        with self._conn:
            cursor = self._conn.cursor()
            cursor.execute(
                "INSERT INTO mock_sms (recipient, body, timestamp, status) VALUES (?, ?, ?, ?)",
                (to_phone, message, now, "MOCK_DELIVERED"),
            )
            msg_id = cursor.lastrowid

        print(f"[DRY-RUN MOCK SMS] -> {to_phone} | Status: DELIVERED | Body: '{message}'")
        return {
            "success": True,
            "message_id": msg_id,
            "provider": "DRY_RUN_MOCK",
            "timestamp": now,
        }
