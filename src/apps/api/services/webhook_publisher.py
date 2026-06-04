"""Signature verification + EventBridge publish for TextUs and HubSpot webhooks."""

import json

from lib.events import publish_event, EventBridgePublishError
from ..auth import verify_hubspot_signature, verify_textus_signature
from .exceptions import InvalidPayload, InvalidWebhookSignature, ServiceError

EVENT_SOURCE = "textus.webhook"


class WebhookPublishError(ServiceError):
    """EventBridge accepted the request but reported failed entries. → 500."""


class WebhookPublisher:
    def __init__(self, *, event_bus_name: str):
        self._bus = event_bus_name

    def publish_textus(self, body_bytes: bytes, signature: str) -> None:
        if not verify_textus_signature(body_bytes, signature):
            raise InvalidWebhookSignature()
        self._publish(body_bytes, detail_type="textus.sms.inbound")

    def publish_hubspot(self, body_bytes: bytes, signature: str) -> None:
        if not verify_hubspot_signature(body_bytes, signature):
            raise InvalidWebhookSignature()
        self._publish(body_bytes, detail_type="hubspot.mql.received")

    def _publish(self, body_bytes: bytes, *, detail_type: str) -> None:
        try:
            body = json.loads(body_bytes)
        except json.JSONDecodeError as e:
            raise InvalidPayload(str(e))
        try:
            publish_event(
                source=EVENT_SOURCE,
                detail_type=detail_type,
                detail=body,
                bus_name=self._bus,
            )
        except EventBridgePublishError as e:
            raise WebhookPublishError(str(e))
        except Exception as e:
            # boto3 ClientError, EndpointResolutionError, network errors, etc.
            # Wrap so the route surfaces a structured 500 instead of a raw traceback.
            raise WebhookPublishError(f"unexpected EventBridge error: {e}")
