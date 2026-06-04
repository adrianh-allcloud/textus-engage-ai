"""Pydantic schemas for the API's HTTP contracts. Grouped by entity, not by direction."""

from .common import OkResponse
from .hubspot import UpdateHubspotRequest, UpdateHubspotResponse

__all__ = [
    "OkResponse",
    "UpdateHubspotRequest",
    "UpdateHubspotResponse",
]
