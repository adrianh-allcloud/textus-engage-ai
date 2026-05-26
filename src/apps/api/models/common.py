"""Generic, entity-neutral response envelopes."""

from typing import Literal

from pydantic import BaseModel


class OkResponse(BaseModel):
    """Generic ack for endpoints that have no other useful data to return."""

    status: Literal["ok"] = "ok"
