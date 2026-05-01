#!/usr/bin/env python3
"""Orchestrator: simulate → ingest → pipeline → alert loop."""
from __future__ import annotations

import argparse
import logging
import time

from alerting import evaluate_row
from config import DB_PATH, MOCK_CSV, ROLLING_WINDOW, SNS_TOPIC_ARN
from database import ensure_db
from ingestion import ingest_rows, load_csv
from pipeline import run_pipeline
from sensor_simulator import simulate_cycle

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def run_loop(iterations: int | None = None, use_csv: bool = False) -> None:
    conn = ensure_db()
    cycle = 0
    try:
        while True:
            cycle += 1
            if use_csv and MOCK_CSV.exists():
                rows = load_csv(MOCK_CSV)[:25]
            else:
                rows = simulate_cycle()

            ok, bad = ingest_rows(conn, rows)
            logger.info("ingested ok=%s bad=%s", ok, bad)

            summaries = run_pipeline(conn)
            logger.info("pipeline summaries written=%s", summaries)

            for r in rows:
                evaluate_row(conn, r, SNS_TOPIC_ARN)

            if iterations is not None and cycle >= iterations:
                break
            time.sleep(1.0)
    finally:
        conn.close()


def main() -> None:
    ap = argparse.ArgumentParser(description="Telemetry alerting demo loop")
    ap.add_argument("--iterations", type=int, default=None, help="Stop after N cycles (default: infinite)")
    ap.add_argument("--csv", action="store_true", help="Ingest slice of mock_data/sample_telemetry.csv each tick")
    args = ap.parse_args()
    run_loop(iterations=args.iterations, use_csv=args.csv)


if __name__ == "__main__":
    main()
