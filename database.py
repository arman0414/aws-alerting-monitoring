"""SQLite persistence for raw telemetry, summaries, and alert log."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

from config import BASE_DIR, DB_PATH


def connect(db_path: Optional[Path] = None) -> sqlite3.Connection:
    path = db_path or DB_PATH
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS telemetry (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT NOT NULL,
            sensor_id TEXT NOT NULL,
            temperature_c REAL NOT NULL,
            pressure_bar REAL NOT NULL,
            vibration_mm_s REAL NOT NULL,
            is_anomaly INTEGER NOT NULL DEFAULT 0,
            raw_json TEXT
        );

        CREATE TABLE IF NOT EXISTS telemetry_summary (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_ts TEXT NOT NULL,
            sensor_id TEXT NOT NULL,
            avg_temp REAL,
            avg_pressure REAL,
            avg_vibration REAL,
            anomaly_count INTEGER,
            record_count INTEGER
        );

        CREATE TABLE IF NOT EXISTS alert_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT NOT NULL,
            sensor_id TEXT,
            metric TEXT,
            value REAL,
            message TEXT,
            sns_message_id TEXT
        );
        """
    )
    conn.commit()


def insert_telemetry(
    conn: sqlite3.Connection,
    row: Dict[str, Any],
) -> int:
    cur = conn.execute(
        """
        INSERT INTO telemetry (ts, sensor_id, temperature_c, pressure_bar, vibration_mm_s, is_anomaly, raw_json)
        VALUES (:ts, :sensor_id, :temperature_c, :pressure_bar, :vibration_mm_s, :is_anomaly, :raw_json)
        """,
        {
            "ts": row["ts"],
            "sensor_id": row["sensor_id"],
            "temperature_c": row["temperature_c"],
            "pressure_bar": row["pressure_bar"],
            "vibration_mm_s": row["vibration_mm_s"],
            "is_anomaly": int(row.get("is_anomaly", 0)),
            "raw_json": json.dumps(row.get("raw", row)),
        },
    )
    conn.commit()
    return int(cur.lastrowid)


def insert_summary(conn: sqlite3.Connection, summary: Dict[str, Any]) -> None:
    conn.execute(
        """
        INSERT INTO telemetry_summary
        (batch_ts, sensor_id, avg_temp, avg_pressure, avg_vibration, anomaly_count, record_count)
        VALUES (:batch_ts, :sensor_id, :avg_temp, :avg_pressure, :avg_vibration, :anomaly_count, :record_count)
        """,
        summary,
    )
    conn.commit()


def insert_alert(
    conn: sqlite3.Connection,
    payload: Dict[str, Any],
) -> int:
    cur = conn.execute(
        """
        INSERT INTO alert_log (ts, sensor_id, metric, value, message, sns_message_id)
        VALUES (:ts, :sensor_id, :metric, :value, :message, :sns_message_id)
        """,
        payload,
    )
    conn.commit()
    return int(cur.lastrowid)


def fetch_last_n(conn: sqlite3.Connection, n: int) -> List[sqlite3.Row]:
    return conn.execute(
        "SELECT * FROM telemetry ORDER BY id DESC LIMIT ?",
        (n,),
    ).fetchall()


def ensure_db() -> sqlite3.Connection:
    conn = connect()
    init_schema(conn)
    return conn
