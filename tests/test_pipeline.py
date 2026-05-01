import sqlite3
import unittest

from database import init_schema, insert_telemetry
from pipeline import run_pipeline


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        init_schema(self.conn)

    def tearDown(self):
        self.conn.close()

    def test_pipeline_writes_summary(self):
        for i in range(12):
            insert_telemetry(
                self.conn,
                {
                    "ts": f"2026-01-01T00:{i:02d}:00+00:00",
                    "sensor_id": "SENSOR-001",
                    "temperature_c": 20.0 + i * 0.1,
                    "pressure_bar": 2.0,
                    "vibration_mm_s": 1.0,
                    "is_anomaly": 0,
                },
            )
        n = run_pipeline(self.conn)
        self.assertGreaterEqual(n, 1)
        rows = self.conn.execute("SELECT COUNT(*) c FROM telemetry_summary").fetchone()
        self.assertGreaterEqual(rows["c"], 1)


if __name__ == "__main__":
    unittest.main()
