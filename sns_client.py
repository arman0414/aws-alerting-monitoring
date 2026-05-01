"""boto3 SNS publish with retries; falls back to console mock without credentials."""
from __future__ import annotations

import json
import logging
import os
import time
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


def _has_aws_creds() -> bool:
    return bool(os.environ.get("AWS_ACCESS_KEY_ID") or os.environ.get("AWS_PROFILE"))


def publish_alert(
    subject: str,
    message: Dict[str, Any],
    topic_arn: str,
    max_retries: int = 3,
) -> str:
    body = json.dumps(message, indent=2, default=str)
    if not _has_aws_creds():
        msg_id = f"mock-{int(time.time() * 1000)}"
        print("\n=== SNS MOCK ===")
        print(f"Topic: {topic_arn}")
        print(f"Subject: {subject}")
        print(body)
        print("=== END MOCK ===\n")
        return msg_id

    import boto3
    from botocore.exceptions import BotoCoreError, ClientError

    client = boto3.client("sns", region_name=os.environ.get("AWS_REGION", "us-east-1"))
    delay = 0.5
    last_exc: Optional[Exception] = None
    for attempt in range(max_retries):
        try:
            resp = client.publish(TopicArn=topic_arn, Subject=subject[:100], Message=body)
            return str(resp.get("MessageId", "unknown"))
        except (ClientError, BotoCoreError) as exc:
            last_exc = exc
            logger.warning("sns publish attempt %s failed: %s", attempt + 1, exc)
            time.sleep(delay)
            delay *= 2
    raise RuntimeError(f"SNS publish failed after retries: {last_exc}")
