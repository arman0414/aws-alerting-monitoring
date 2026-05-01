"""Generate mock telemetry for five sensors with occasional anomalies."""
from __future__ import annotations

import random
from datetime import datetime, timezone
from typing import Any, Dict, Iterator, List

from config import ANOMALY_INJECTION_RATE, SENSOR_IDS


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def generate_reading(sensor_id: str) -> Dict[str, Any]:
    inject = random.random() < ANOMALY_INJECTION_RATE
    temp = random.uniform(18.0, 35.0)
    pressure = random.uniform(1.0, 3.0)
    vibration = random.uniform(0.5, 4.0)

    if inject:
        choice = random.choice(["temp", "pressure", "vibration"])
        if choice == "temp":
            temp = random.uniform(88.0, 95.0)
        elif choice == "pressure":
            pressure = random.uniform(5.3, 6.0)
        else:
            vibration = random.uniform(11.5, 14.0)

    return {
        "ts": _now_iso(),
        "sensor_id": sensor_id,
        "temperature_c": round(temp, 3),
        "pressure_bar": round(pressure, 3),
        "vibration_mm_s": round(vibration, 3),
        "is_anomaly": int(inject),
    }


def simulate_cycle() -> List[Dict[str, Any]]:
    return [generate_reading(sid) for sid in SENSOR_IDS]


def stream_forever(interval_sec: float = 1.0) -> Iterator[List[Dict[str, Any]]]:
    import time

    while True:
        yield simulate_cycle()
        time.sleep(interval_sec)
