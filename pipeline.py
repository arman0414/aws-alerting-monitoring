"""ETL: extract recent telemetry, compute rolling aggregates, load summaries."""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from statistics import mean
from typing import Any, DefaultDict, Dict, List

import sqlite3

from config import ROLLING_WINDOW
from database import fetch_last_n, insert_summary


def _batch_ts() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def run_pipeline(conn: sqlite3.Connection) -> int:
    rows = list(fetch_last_n(conn, ROLLING_WINDOW * 5))
    if not rows:
        return 0

    by_sensor: DefaultDict[str, List[sqlite3.Row]] = defaultdict(list)
    for r in rows:
        by_sensor[r["sensor_id"]].append(r)

    batch_ts = _batch_ts()
    written = 0
    for sensor_id, group in by_sensor.items():
        if not group:
            continue
        avg_temp = mean(float(x["temperature_c"]) for x in group)
        avg_pressure = mean(float(x["pressure_bar"]) for x in group)
        avg_vibration = mean(float(x["vibration_mm_s"]) for x in group)
        anomaly_count = sum(int(x["is_anomaly"]) for x in group)
        summary: Dict[str, Any] = {
            "batch_ts": batch_ts,
            "sensor_id": sensor_id,
            "avg_temp": round(avg_temp, 4),
            "avg_pressure": round(avg_pressure, 4),
            "avg_vibration": round(avg_vibration, 4),
            "anomaly_count": anomaly_count,
            "record_count": len(group),
        }
        insert_summary(conn, summary)
        written += 1
    return written
