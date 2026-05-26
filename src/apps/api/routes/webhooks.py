"""Webhook routes — thin wrappers over WebhookPublisher."""

from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Request

from ..dependencies import get_webhook_publisher
from ..models.common import OkResponse
from ..services.exceptions import InvalidPayload, InvalidWebhookSignature
from ..services.webhook_publisher import WebhookPublisher, WebhookPublishError

router = APIRouter()


@router.post("/textus", response_model=OkResponse)
async def textus_webhook(
    request: Request,
    publisher: Annotated[WebhookPublisher, Depends(get_webhook_publisher)],
    x_textus_signature: str = Header(..., alias="X-TextUs-Signature"),
):
    body_bytes = await request.body()
    try:
        publisher.publish_textus(body_bytes, x_textus_signature)
    except InvalidWebhookSignature:
        raise HTTPException(status_code=401, detail="invalid signature")
    except InvalidPayload:
        raise HTTPException(status_code=400, detail="invalid json")
    except WebhookPublishError:
        raise HTTPException(status_code=500, detail="failed to publish event")
    return OkResponse()


@router.post("/hubspot", response_model=OkResponse)
async def hubspot_webhook(
    request: Request,
    publisher: Annotated[WebhookPublisher, Depends(get_webhook_publisher)],
    x_hubspot_signature_v3: str = Header(..., alias="X-HubSpot-Signature-v3"),
):
    body_bytes = await request.body()
    try:
        publisher.publish_hubspot(body_bytes, x_hubspot_signature_v3)
    except InvalidWebhookSignature:
        raise HTTPException(status_code=401, detail="invalid signature")
    except InvalidPayload:
        raise HTTPException(status_code=400, detail="invalid json")
    except WebhookPublishError:
        raise HTTPException(status_code=500, detail="failed to publish event")
    return OkResponse()
