"""Agent tool routes — thin wrappers over service classes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from ..models.hubspot import UpdateHubspotRequest, UpdateHubspotResponse
from ..models.lead import LeadContextResponse
from ..models.sms import SendSmsRequest, SendSmsResponse

from ..auth import require_api_key
from ..dependencies import (
    get_hubspot_service,
    get_lead_context_service,
    get_textus_service,
)
from ..services.exceptions import (
    LeadNotFound,
    ServiceMisconfigured,
    UpstreamConnectionError,
    UpstreamNotFound,
    UpstreamRejected,
    UpstreamServerError,
    UpstreamTimeout,
)
from ..services.hubspot import HubspotService
from ..services.lead_context import LeadContextService
from ..services.textus import TextusService

router = APIRouter()


@router.get("/lead-context", response_model=LeadContextResponse, dependencies=[Depends(require_api_key)])
def lead_context(
    service: Annotated[LeadContextService, Depends(get_lead_context_service)],
    lead_id: str = Query(...),
):
    try:
        return service.fetch(lead_id)
    except LeadNotFound:
        raise HTTPException(status_code=404, detail=f"lead {lead_id} not found")


@router.post("/update-hubspot", response_model=UpdateHubspotResponse, dependencies=[Depends(require_api_key)])
def update_hubspot(
    req: UpdateHubspotRequest,
    service: Annotated[HubspotService, Depends(get_hubspot_service)],
):
    try:
        service.update_contact(req.hubspot_vid, req.properties)
        return UpdateHubspotResponse(vid=req.hubspot_vid)
    except UpstreamNotFound:
        raise HTTPException(status_code=404, detail=f"hubspot contact {req.hubspot_vid} not found")
    except UpstreamRejected as e:
        raise HTTPException(status_code=400, detail=str(e))
    except UpstreamTimeout:
        raise HTTPException(status_code=504, detail="hubspot upstream timed out")
    except UpstreamConnectionError:
        raise HTTPException(status_code=502, detail="hubspot upstream connection failed")
    except UpstreamServerError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except ServiceMisconfigured as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/send-sms", response_model=SendSmsResponse, dependencies=[Depends(require_api_key)])
def send_sms(
    req: SendSmsRequest,
    service: Annotated[TextusService, Depends(get_textus_service)],
):
    try:
        result = service.send_sms(lead_id=req.lead_id, body=req.body)
        return SendSmsResponse(
            message_id=result.message_id,
            textus_message_id=result.textus_message_id,
        )
    except UpstreamRejected as e:
        raise HTTPException(status_code=400, detail=str(e))
    except UpstreamTimeout:
        raise HTTPException(status_code=504, detail="textus upstream timed out")
    except UpstreamConnectionError:
        raise HTTPException(status_code=502, detail="textus upstream connection failed")
    except UpstreamServerError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except ServiceMisconfigured as e:
        raise HTTPException(status_code=500, detail=str(e))
