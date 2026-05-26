"""Synchronous SMS send via TextUs — request + response."""

from typing import Literal

from pydantic import BaseModel, Field


class SendSmsRequest(BaseModel):
    lead_id: str = Field(..., min_length=1, description="Recipient phone in E.164 format")
    body: str = Field(..., min_length=1, max_length=1600)


class SendSmsResponse(BaseModel):
    status: Literal["ok"] = "ok"
    message_id: str
    textus_message_id: str = ""  # may be empty when TextUs accepted but didn't return an id
