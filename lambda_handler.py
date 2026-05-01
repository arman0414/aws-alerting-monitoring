"""AWS Lambda entry: SNS → log → 200 OK."""
from __future__ import annotations

import json
import logging
from typing import Any, Dict

logger = logging.getLogger()
if not logger.handlers:
    logging.basicConfig(level=logging.INFO)


def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Expects typical SNS-wrapped event when subscribed to a topic.
    Logs payload for CloudWatch and returns success.
    """
    logger.info("Lambda invoked records=%s", json.dumps(event)[:5000])
    # Unwrap first SNS message if present
    try:
        records = event.get("Records", [])
        for rec in records:
            sns = rec.get("Sns", {})
            subject = sns.get("Subject")
            msg = sns.get("Message")
            logger.info("SNS subject=%s message=%s", subject, msg)
    except Exception as exc:  # noqa: BLE001
        logger.warning("parse warning: %s", exc)

    return {"statusCode": 200, "body": json.dumps({"ok": True})}
