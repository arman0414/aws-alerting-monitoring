"""Read telemetry from simulator or CSV, validate, persist."""
from __future__ import annotations

import csv
import logging
from pathlib import Path
from typing import Any, Dict, Iterable, List, Tuple

import sqlite3

from validator import validate_record

logger = logging.getLogger(__name__)


def ingest_rows(conn: sqlite3.Connection, rows: Iterable[Dict[str, Any]]) -> Tuple[int, int]:
    from database import insert_telemetry

    ok, bad = 0, 0
    for row in rows:
        valid, msg = validate_record(row)
        if not valid:
            logger.warning("reject: %s | %s", msg, row)
            bad += 1
            continue
        insert_telemetry(conn, row)
        ok += 1
    return ok, bad


def load_csv(path: Path) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            r["temperature_c"] = float(r["temperature_c"])
            r["pressure_bar"] = float(r["pressure_bar"])
            r["vibration_mm_s"] = float(r["vibration_mm_s"])
            r["is_anomaly"] = int(r.get("is_anomaly") or 0)
            out.append(r)
    return out
