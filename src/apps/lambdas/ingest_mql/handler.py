"""HubSpot MQL ingest Lambda: validates payload, writes Lead row, publishes lead.created event."""

import json
import os
from datetime import datetime, timezone

from aws_lambda_powertools import Logger, Tracer
from aws_lambda_powertools.utilities.idempotency import (
    DynamoDBPersistenceLayer,
    IdempotencyConfig,
    idempotent,
)

from lib.events import publish_event, EventBridgePublishError
from lib.schemas.leads import Lead

logger = Logger()
tracer = Tracer()

EVENT_BUS_NAME = os.environ["EVENT_BUS_NAME"]
IDEMPOTENCY_TABLE = os.environ["IDEMPOTENCY_TABLE"]

persistence_layer = DynamoDBPersistenceLayer(table_name=IDEMPOTENCY_TABLE)

# Hash on HubSpot contact ID only (not full event); 24h TTL (see docs/implementation-notes.md).
idempotency_config = IdempotencyConfig(
    event_key_jmespath='detail."vid" || detail."objectId" || detail."id"',
    expires_after_seconds=86400,
)


@logger.inject_lambda_context
@tracer.capture_lambda_handler
@idempotent(persistence_store=persistence_layer, config=idempotency_config)
def handler(event, context):
    detail = event.get("detail", {})
    if isinstance(detail, str):
        detail = json.loads(detail)

    logger.info("Processing MQL event", extra={"detail_keys": list(detail.keys())})

    now = datetime.now(timezone.utc)
    now_str = now.isoformat()

    # Phone (E.164) is the canonical lead_id; no normalization needed.
    properties = detail.get("properties", {})
    phone = properties.get("phone", {}).get("value", "")
    if not phone:
        logger.error("No phone number in webhook payload — cannot assign lead_id")
        raise ValueError("Missing phone number in HubSpot MQL payload")

    lead_id = phone

    # HubSpot contact ID kept for cross-reference.
    hubspot_vid = detail.get("vid") or detail.get("objectId") or detail.get("id")
    hubspot_vid = str(hubspot_vid) if hubspot_vid else ""

    Lead(
        lead_id=lead_id,
        phone=phone,
        hubspot_vid=hubspot_vid,
        status="MQL",
        source="hubspot",
        created_at=now,
        updated_at=now,
        email=properties.get("email", {}).get("value", "") or None,
        first_name=properties.get("firstname", {}).get("value", "") or None,
        last_name=properties.get("lastname", {}).get("value", "") or None,
        company=properties.get("company", {}).get("value", "") or None,
        lead_source=properties.get("hs_analytics_source", {}).get("value", "") or None,
        utm_source=properties.get("utm_source", {}).get("value", "") or None,
        utm_medium=properties.get("utm_medium", {}).get("value", "") or None,
        utm_campaign=properties.get("utm_campaign", {}).get("value", "") or None,
        utm_content=properties.get("utm_content", {}).get("value", "") or None,
        utm_term=properties.get("utm_term", {}).get("value", "") or None,
        enrichment_status="pending",
        raw_hubspot_payload=json.dumps(detail),
    ).save()
    logger.info("Lead profile created", extra={"lead_id": lead_id})

    try:
        publish_event(
            source="textus.ingest",
            detail_type="lead.created",
            detail={"lead_id": lead_id, "timestamp": now_str},
            bus_name=EVENT_BUS_NAME,
        )
    except EventBridgePublishError:
        logger.exception("EventBridge publish failed", extra={"lead_id": lead_id})
        raise
    logger.info("Published lead.created event", extra={"lead_id": lead_id})

    return {"statusCode": 200, "body": json.dumps({"lead_id": lead_id})}
