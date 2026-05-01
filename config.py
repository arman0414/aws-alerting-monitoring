"""Thresholds, sensor IDs, SNS settings."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "telemetry.db"
MOCK_CSV = BASE_DIR / "mock_data" / "sample_telemetry.csv"

SENSOR_IDS = [f"SENSOR-{i:03d}" for i in range(1, 6)]

# Alert thresholds (breach if value exceeds max or below min where applicable)
THRESHOLDS = {
    "temperature_c": {"min": 15.0, "max": 85.0},
    "pressure_bar": {"min": 0.7, "max": 5.5},
    "vibration_mm_s": {"min": 0.0, "max": 11.0},
}

SNS_TOPIC_ARN = os.environ.get("SNS_TOPIC_ARN", "arn:aws:sns:us-east-1:000000000000:telemetry-alerts-placeholder")

# Pipeline: rolling window size for summaries
ROLLING_WINDOW = 10

ANOMALY_INJECTION_RATE = 0.10
