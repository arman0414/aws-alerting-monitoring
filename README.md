# AWS Real-Time Alerting & Monitoring System

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![SQLite](https://img.shields.io/badge/SQLite-3-lightgrey.svg)
![AWS SNS](https://img.shields.io/badge/AWS-SNS-orange.svg)

Local-first telemetry pipeline: mock sensors → validation → SQLite → rolling ETL summaries → threshold-based alerts with SNS (real when credentials exist, mocked otherwise). Includes an AWS Lambda handler suitable for SNS-triggered deployments.

## Architecture (ASCII)

```
 sensor_simulator.py
         │
         ▼
   validator.py ──reject──► logs
         │ pass
         ▼
   ingestion.py ─────────► SQLite `telemetry`
         │
         ▼
    pipeline.py ─────────► SQLite `telemetry_summary`
         │
         ▼
    alerting.py ─────────► sns_client.py ──► AWS SNS (or console mock)
         │
         ▼
     alert_log table
```

## Modules

| File | Purpose |
|------|---------|
| `main.py` | Endless 1s loop: simulate/CSV slice → ingest → pipeline → alert |
| `sensor_simulator.py` | Five sensors; realistic ranges; ~10% synthetic anomalies |
| `validator.py` | Field, type, and sanity-range validation |
| `ingestion.py` | Batch insert clean rows; malformed rows logged and skipped |
| `pipeline.py` | Rolling aggregates per sensor from last N×5 readings |
| `alerting.py` | Threshold checks; persists `alert_log`; publishes SNS |
| `sns_client.py` | boto3 publish with exponential backoff; mock without creds |
| `lambda_handler.py` | Parses SNS-wrapped events; CloudWatch-friendly logging |
| `database.py` | Schema + CRUD helpers |
| `config.py` | Thresholds, topic ARN, paths |

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/build_sample_telemetry.py  # regenerates mock CSV if needed
```

## Run locally

```bash
# default: live random simulator, 1 Hz
python main.py --iterations 3

# ingest repeating slice of CSV each tick
python main.py --iterations 2 --csv
```

### Environment variables (real SNS)

- `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` (or instance role / SSO profile)
- `AWS_REGION` (default `us-east-1`)
- `SNS_TOPIC_ARN` — must be a real topic ARN

Without credentials, `sns_client.py` prints a formatted **mock alert** block to stdout.

### Sample mock output

```
=== SNS MOCK ===
Topic: arn:aws:sns:...
Subject: ALERT SENSOR-001 temperature_c=90.0
{ "sensor_id": "SENSOR-001", ... }
=== END MOCK ===
```

## Tests

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
```

## Deploy `lambda_handler.py` to AWS Lambda (step-by-step)

1. **Package** — zip `lambda_handler.py` (add dependencies only if you expand logic).
2. **Console** → Lambda → **Create function** → Author from scratch → Python 3.12 runtime.
3. Upload the zip as function code.
4. **Add trigger** → SNS → select your topic → acknowledge IAM dialog.
5. **Test** — publish a message to the topic; check **Monitor → Logs** for `Lambda invoked` lines.
6. For production, attach a role with `logs:CreateLogGroup`, `logs:CreateLogStream`, `logs:PutLogEvents`.

## Known limitations

- Simulator anomalies are random, not predictive ML.
- `main.py --csv` reuses the first 25 CSV rows each tick for a deterministic demo load.
- Lambda zip above is minimal; add `boto3` layer if your handler grows AWS calls.

## Future improvements

- Kinesis / IoT Core ingestion, DynamoDB hot path, PagerDuty webhook fan-out.
