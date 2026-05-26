"""HubSpot CRM update request + response."""

from typing import Literal

from pydantic import BaseModel, Field


class UpdateHubspotRequest(BaseModel):
    hubspot_vid: str = Field(..., min_length=1)
    properties: dict = Field(...)


class UpdateHubspotResponse(BaseModel):
    status: Literal["ok"] = "ok"
    vid: str
