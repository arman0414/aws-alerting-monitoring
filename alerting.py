"""Evaluate latest telemetry vs thresholds; publish SNS; log alerts."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import sqlite3

from config import THRESHOLDS
from database import insert_alert
from sns_client import publish_alert


def _ts() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def evaluate_row(
    conn: sqlite3.Connection,
    row: Dict[str, Any],
    topic_arn: str,
) -> List[int]:
    alerts: List[int] = []
    sid = row["sensor_id"]

    checks = [
        ("temperature_c", float(row["temperature_c"]), THRESHOLDS["temperature_c"]),
        ("pressure_bar", float(row["pressure_bar"]), THRESHOLDS["pressure_bar"]),
        ("vibration_mm_s", float(row["vibration_mm_s"]), THRESHOLDS["vibration_mm_s"]),
    ]

    for metric, value, bounds in checks:
        lo, hi = bounds["min"], bounds["max"]
        breach = value < lo or value > hi
        if not breach:
            continue
        msg = {
            "sensor_id": sid,
            "metric": metric,
            "value": value,
            "bounds": bounds,
            "ts": row.get("ts", _ts()),
        }
        subject = f"ALERT {sid} {metric}={value}"
        mid = publish_alert(subject, msg, topic_arn)
        aid = insert_alert(
            conn,
            {
                "ts": _ts(),
                "sensor_id": sid,
                "metric": metric,
                "value": value,
                "message": subject,
                "sns_message_id": mid,
            },
        )
        alerts.append(aid)
    return alerts
