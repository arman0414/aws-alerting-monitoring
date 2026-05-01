import sqlite3
import unittest
from unittest.mock import patch

from alerting import evaluate_row
from database import init_schema


class AlertingTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        init_schema(self.conn)

    def tearDown(self):
        self.conn.close()

    @patch("alerting.publish_alert", return_value="msgid-1")
    def test_triggers_on_high_temp(self, _mock_pub):
        row = {
            "ts": "2026-01-01T00:00:00+00:00",
            "sensor_id": "SENSOR-001",
            "temperature_c": 90.0,
            "pressure_bar": 2.0,
            "vibration_mm_s": 1.0,
            "is_anomaly": 1,
        }
        ids = evaluate_row(self.conn, row, "arn:aws:sns:us-east-1:123:topic")
        self.assertTrue(ids)
        logged = self.conn.execute("SELECT COUNT(*) c FROM alert_log").fetchone()
        self.assertGreaterEqual(logged["c"], 1)


if __name__ == "__main__":
    unittest.main()
