"""Read the messages-table DynamoDB Stream and surface agent reply rows.

`_parse_outbound` is a pure record→event filter (unit-tested). `MessageStreamReader`
(Task 3) handles shard iteration in a background thread and enqueues ReplyEvents.
"""

import queue
import threading
import time
from dataclasses import dataclass

import boto3


@dataclass
class ReplyEvent:
    message_id: str
    body: str
    status: str
    timestamp: str
    is_new: bool  # True for the INSERT that first carries the reply


def _parse_outbound(record: dict, lead_id: str):
    """Return a ReplyEvent for an outbound message row matching lead_id, else None."""
    event_name = record.get("eventName")
    if event_name not in ("INSERT", "MODIFY"):
        return None
    image = (record.get("dynamodb") or {}).get("NewImage")
    if not image:
        return None
    if image.get("lead_id", {}).get("S") != lead_id:
        return None
    if image.get("direction", {}).get("S") != "outbound":
        return None
    return ReplyEvent(
        message_id=image.get("message_id", {}).get("S", ""),
        body=image.get("body", {}).get("S", ""),
        status=image.get("status", {}).get("S", ""),
        timestamp=image.get("timestamp", {}).get("S", ""),
        is_new=(event_name == "INSERT"),
    )
