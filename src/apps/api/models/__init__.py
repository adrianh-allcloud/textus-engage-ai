"""Pydantic schemas for the API's HTTP contracts. Grouped by entity, not by direction."""

from .common import OkResponse
from .hubspot import UpdateHubspotRequest, UpdateHubspotResponse
from .lead import LeadContextResponse, LeadProfile, RecentMessage
from .sms import SendSmsRequest, SendSmsResponse

__all__ = [
    "LeadContextResponse",
    "LeadProfile",
    "OkResponse",
    "RecentMessage",
    "SendSmsRequest",
    "SendSmsResponse",
    "UpdateHubspotRequest",
    "UpdateHubspotResponse",
]
