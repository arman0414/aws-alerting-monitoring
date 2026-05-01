#!/usr/bin/env python3
"""Generate mock_data/sample_telemetry.csv with 200 rows."""
from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "mock_data" / "sample_telemetry.csv"
SENSORS = [f"SENSOR-{i:03d}" for i in range(1, 6)]


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    rng = random.Random(42)
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    rows = []
    for i in range(200):
        ts = (start + timedelta(minutes=i)).isoformat()
        sid = SENSORS[i % len(SENSORS)]
        inject = rng.random() < 0.10
        temp = rng.uniform(18.0, 32.0)
        pressure = rng.uniform(1.0, 3.0)
        vib = rng.uniform(0.5, 4.0)
        if inject:
            choice = rng.choice(["t", "p", "v"])
            if choice == "t":
                temp = rng.uniform(88.0, 95.0)
            elif choice == "p":
                pressure = rng.uniform(5.3, 6.0)
            else:
                vib = rng.uniform(11.5, 14.0)
        rows.append(
            {
                "ts": ts,
                "sensor_id": sid,
                "temperature_c": round(temp, 3),
                "pressure_bar": round(pressure, 3),
                "vibration_mm_s": round(vib, 3),
                "is_anomaly": int(inject),
            }
        )

    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["ts", "sensor_id", "temperature_c", "pressure_bar", "vibration_mm_s", "is_anomaly"],
        )
        w.writeheader()
        w.writerows(rows)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
