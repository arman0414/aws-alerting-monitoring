"""Validate telemetry records: fields, types, ranges."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Tuple

REQUIRED_FIELDS = ("ts", "sensor_id", "temperature_c", "pressure_bar", "vibration_mm_s")


def validate_record(row: Dict[str, Any]) -> Tuple[bool, str]:
    for f in REQUIRED_FIELDS:
        if f not in row:
            return False, f"missing field: {f}"

    if not isinstance(row["sensor_id"], str) or not row["sensor_id"].strip():
        return False, "sensor_id must be non-empty string"

    for num_key in ("temperature_c", "pressure_bar", "vibration_mm_s"):
        try:
            float(row[num_key])
        except (TypeError, ValueError):
            return False, f"{num_key} must be numeric"

    # loose ISO parse
    try:
        datetime.fromisoformat(str(row["ts"]).replace("Z", "+00:00"))
    except ValueError:
        return False, "ts must be ISO-8601 parseable"

    t = float(row["temperature_c"])
    p = float(row["pressure_bar"])
    v = float(row["vibration_mm_s"])

    if not (-50 <= t <= 150):
        return False, "temperature_c out of plausible range"
    if not (0 <= p <= 20):
        return False, "pressure_bar out of plausible range"
    if not (0 <= v <= 50):
        return False, "vibration_mm_s out of plausible range"

    return True, "ok"


def validate_batch(rows: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[str]]:
    good: List[Dict[str, Any]] = []
    errors: List[str] = []
    for idx, row in enumerate(rows):
        ok, msg = validate_record(row)
        if ok:
            good.append(row)
        else:
            errors.append(f"row {idx}: {msg}")
    return good, errors
