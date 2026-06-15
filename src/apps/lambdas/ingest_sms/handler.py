"""TextUs SMS ingest Lambda: writes Message row, upserts Session, publishes sms.received event."""

import json
import os
import time
import uuid

from aws_lambda_powertools import Logger, Tracer
from aws_lambda_powertools.utilities.idempotency import (
    DynamoDBPersistenceLayer,
    IdempotencyConfig,
    idempotent,
)

from lib.events import publish_event, EventBridgePublishError
from lib.schemas.messages import Message
from lib.schemas.sessions import Session
from lib.time import normalize_iso, now_iso

logger = Logger()
tracer = Tracer()

EVENT_BUS_NAME = os.environ["EVENT_BUS_NAME"]
IDEMPOTENCY_TABLE = os.environ["IDEMPOTENCY_TABLE"]

persistence_layer = DynamoDBPersistenceLayer(table_name=IDEMPOTENCY_TABLE)

SESSION_TTL_HOURS = 24

# Normalize TextUs direction variants to canonical inbound/outbound.
_DIRECTION_MAP = {
    "in":        "inbound",
    "incoming":  "inbound",
    "out":       "outbound",
    "outgoing":  "outbound",
}

# Hash on (message_id, status) so each state transition is processed once; 24h TTL (see docs/implementation-notes.md).
idempotency_config = IdempotencyConfig(
    event_key_jmespath='[detail.message."id", detail.message.status]',
    expires_after_seconds=86400,
)


@logger.inject_lambda_context
@tracer.capture_lambda_handler
@idempotent(persistence_store=persistence_layer, config=idempotency_config)
def handler(event, context):
    detail = event.get("detail", {})
    if isinstance(detail, str):
        detail = json.loads(detail)

    logger.info("Processing SMS event", extra={"detail_keys": list(detail.keys())})

    now = now_iso()

    action = detail.get("action", "")
    message = detail.get("message", {})
    conversation = detail.get("conversation", {})

    message_id = message.get("id", "") or detail.get("id", "")
    message_body = message.get("body", "")
    direction = message.get("direction", "")
    message_status = message.get("status", "")
    display_timestamp = message.get("displayTimestamp", "")

    conversation_slug = conversation.get("slug", "")
    lead_phone = conversation.get("phoneNumber", "")

    assigned_contact = conversation.get("assignedContact", {})
    contact_name = assigned_contact.get("name", "")
    contact_id = assigned_contact.get("id", "")

    if not lead_phone:
        logger.error("No phoneNumber in conversation payload")
        raise ValueError("Missing conversation.phoneNumber in TextUs webhook")

    # Phone (E.164) is the canonical lead_id — same value HubSpot MQL events use.
    lead_id = lead_phone

    # Outbound delivery callbacks update the originating row in place; no new row, no publish (see docs/implementation-notes.md).
    normalized_direction = _DIRECTION_MAP.get(direction, direction)
    if normalized_direction == "outbound":
        if not message_id:
            logger.warning(
                "Outbound webhook missing message.id; cannot reconcile",
                extra={"lead_id": lead_id, "status": message_status},
            )
            return {"statusCode": 200, "body": json.dumps({"skipped": "outbound without message_id"})}

        # GSI lookup by textus_message_id (sparse, KEYS_ONLY).
        items = list(Message.textus_message_id_index.query(message_id))
        if not items:
            logger.warning(
                "Outbound delivery callback for unknown message; ignoring",
                extra={"lead_id": lead_id, "textus_message_id": message_id, "status": message_status},
            )
            return {"statusCode": 200, "body": json.dumps({"skipped": "unknown outbound message"})}

        # Same field set as inbound rows so reads don't branch on direction.
        for item in items:
            item.update(actions=[
                Message.status.set(message_status),
                Message.conversation_slug.set(conversation_slug),
                Message.contact_id.set(contact_id),
                Message.contact_name.set(contact_name),
                Message.action.set(action),
                Message.raw_payload.set(json.dumps(detail)),
            ])
        logger.info(
            "Outbound delivery callback applied",
            extra={
                "lead_id": lead_id,
                "textus_message_id": message_id,
                "status": message_status,
                "row_count": len(items),
            },
        )
        return {"statusCode": 200, "body": json.dumps({"updated": len(items)})}

    # message_id is an opaque UUID4; timestamp normalized to +0000; textus_message_id omitted when missing (sparse GSI key).
    received_at = normalize_iso(display_timestamp) if display_timestamp else now
    msg_kwargs = dict(
        lead_id=lead_id,
        message_id=str(uuid.uuid4()),
        timestamp=received_at,
        direction=normalized_direction,
        body=message_body,
        conversation_slug=conversation_slug,
        contact_name=contact_name,
        contact_id=contact_id,
        action=action,
        status=message_status,
        raw_payload=json.dumps(detail),
    )
    if message_id:
        msg_kwargs["textus_message_id"] = str(message_id)
    Message(**msg_kwargs).save()
    logger.info("Message stored", extra={"lead_id": lead_id, "action": action})

    # Upsert session — update preserves fields added by the agent.
    session_id = conversation_slug or f"session-{lead_id}"
    ttl = int(time.time()) + (SESSION_TTL_HOURS * 3600)
    Session(session_id=session_id).update(actions=[
        Session.lead_id.set(lead_id),
        Session.last_activity.set(now),
        Session.status.set("active"),
        Session.ttl.set(ttl),
    ])

    try:
        publish_event(
            source="textus.ingest",
            detail_type="sms.received",
            detail={
                "lead_id": lead_id,
                "session_id": session_id,
                "conversation_slug": conversation_slug,
                "message_body": message_body,
                "action": action,
                "contact_name": contact_name,
                "timestamp": now,
            },
            bus_name=EVENT_BUS_NAME,
        )
    except EventBridgePublishError:
        logger.exception("EventBridge publish failed", extra={"lead_id": lead_id})
        raise
    logger.info("Published sms.received event", extra={"lead_id": lead_id})

    return {"statusCode": 200, "body": json.dumps({"lead_id": lead_id})}
