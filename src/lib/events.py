"""EventBridge publish helper: JSON-encodes detail and raises on FailedEntryCount > 0."""

import json

import boto3


_default_client = boto3.client("events")


class EventBridgePublishError(RuntimeError):
    """Raised when EventBridge accepts the request but reports failed entries."""


def publish_event(
    *,
    source: str,
    detail_type: str,
    detail: dict,
    bus_name: str,
    client=None,
) -> None:
    """Kwargs-only so callers can't silently swap Source/DetailType/detail/bus_name positionally."""
    eb = client if client is not None else _default_client
    response = eb.put_events(
        Entries=[
            {
                "Source": source,
                "DetailType": detail_type,
                "Detail": json.dumps(detail),
                "EventBusName": bus_name,
            }
        ]
    )
    failed = response.get("FailedEntryCount", 0)
    if failed:
        raise EventBridgePublishError(
            f"EventBridge reported {failed} failed entries: {response.get('Entries', [])}"
        )
