"""Lead-context shapes: profile, recent message projection, full response."""

from pydantic import BaseModel


class LeadProfile(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    email: str | None = None
    status: str | None = None


class RecentMessage(BaseModel):
    message_id: str
    direction: str
    status: str
    body: str
    timestamp: str


class LeadContextResponse(BaseModel):
    lead_id: str
    profile: LeadProfile
    recent_messages: list[RecentMessage]
