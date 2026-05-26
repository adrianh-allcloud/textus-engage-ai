"""HTTP response classifier for the TextUs Messages API (2xx/4xx/5xx → SUCCESS/REJECTED/RETRY)."""

from enum import Enum


class TextusResponse(str, Enum):
    SUCCESS = "success"
    REJECTED = "rejected"
    RETRY = "retry"
    UNKNOWN = "unknown"


def classify_textus_response(resp) -> TextusResponse:
    status = resp.status
    if 200 <= status < 300:
        return TextusResponse.SUCCESS
    if 400 <= status < 500:
        return TextusResponse.REJECTED
    if 500 <= status < 600:
        return TextusResponse.RETRY
    return TextusResponse.UNKNOWN
