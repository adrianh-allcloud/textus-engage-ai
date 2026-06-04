"""CRM (HubSpot) integration route.

Not an agent-"tools" collection — that grouping is gone. The lead-context read
moved in-process to the agent and SMS sending is isolated to the dispatch lambda,
so the only thing the API still does for the agent is the HubSpot write. It lives
here because the API is the credential boundary: the agent container never holds
HubSpot keys — it POSTs here, and this Lambda makes the upstream call.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from ..models.hubspot import UpdateHubspotRequest, UpdateHubspotResponse

from ..auth import require_api_key
from ..dependencies import get_hubspot_service
from ..services.exceptions import (
    ServiceMisconfigured,
    UpstreamConnectionError,
    UpstreamNotFound,
    UpstreamRejected,
    UpstreamServerError,
    UpstreamTimeout,
)
from ..services.hubspot import HubspotService

router = APIRouter()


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
