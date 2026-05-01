import unittest

from validator import validate_record


class ValidatorTests(unittest.TestCase):
    def test_valid(self):
        ok, msg = validate_record(
            {
                "ts": "2026-01-01T12:00:00+00:00",
                "sensor_id": "SENSOR-001",
                "temperature_c": 22.0,
                "pressure_bar": 2.0,
                "vibration_mm_s": 1.0,
            }
        )
        self.assertTrue(ok)
        self.assertEqual(msg, "ok")

    def test_missing_field(self):
        ok, msg = validate_record({"ts": "2026-01-01T12:00:00+00:00", "sensor_id": "x"})
        self.assertFalse(ok)
        self.assertIn("missing", msg)

    def test_bad_numeric(self):
        ok, msg = validate_record(
            {
                "ts": "2026-01-01T12:00:00+00:00",
                "sensor_id": "SENSOR-001",
                "temperature_c": "nan",
                "pressure_bar": 2.0,
                "vibration_mm_s": 1.0,
            }
        )
        self.assertFalse(ok)


if __name__ == "__main__":
    unittest.main()
