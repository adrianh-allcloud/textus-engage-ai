"""TextUs API client + Message audit row writer."""

import json
import uuid
from datetime import datetime, timezone
from typing import NamedTuple

import urllib3

from lib.enums import Direction, Status
from lib.http import classify_textus_response, TextusResponse
from lib.schemas.messages import Message
from lib.time import to_iso
from .exceptions import (
    ServiceMisconfigured,
    UpstreamConnectionError,
    UpstreamRejected,
    UpstreamServerError,
    UpstreamTimeout,
)


class SendResult(NamedTuple):
    message_id: str
    textus_message_id: str


class TextusService:
    def __init__(
        self,
        *,
        http: urllib3.PoolManager,
        api_key: str,
        account_slug: str,
        base_url: str,
    ):
        if not api_key or not account_slug:
            raise ServiceMisconfigured("textus credentials not configured")
        self._http = http
        self._api_key = api_key
        self._account_slug = account_slug
        self._base_url = base_url

    def send_sms(self, *, lead_id: str, body: str) -> SendResult:
        message_id = str(uuid.uuid4())
        timestamp = to_iso(datetime.now(timezone.utc))

        try:
            resp = self._http.request(
                "POST",
                f"{self._base_url}/{self._account_slug}/messages",
                body=json.dumps({"to": lead_id, "body": body, "channel": "sms"}).encode(),
                headers={
                    "Authorization": f"Bearer {self._api_key}",
                    "Content-Type": "application/json",
                    "Accept": "application/vnd.textus+jsonld",
                },
                timeout=urllib3.Timeout(connect=5, read=20),
            )
        except urllib3.exceptions.MaxRetryError:
            self._record(lead_id, message_id, timestamp, body, Status.FAILED, None)
            raise UpstreamConnectionError("textus")
        except urllib3.exceptions.TimeoutError:
            self._record(lead_id, message_id, timestamp, body, Status.FAILED, None)
            raise UpstreamTimeout("textus")

        outcome = classify_textus_response(resp)
        if outcome is TextusResponse.SUCCESS:
            try:
                data = json.loads(resp.data.decode())
            except json.JSONDecodeError:
                data = {}
            textus_id = data.get("id", "")
            self._record(lead_id, message_id, timestamp, body, data.get("deliveryState", Status.SENT), textus_id or None)
            return SendResult(message_id=message_id, textus_message_id=textus_id)

        if outcome is TextusResponse.REJECTED:
            self._record(lead_id, message_id, timestamp, body, Status.REJECTED, None)
            raise UpstreamRejected(f"textus HTTP {resp.status}")
        # RETRY or UNKNOWN
        self._record(lead_id, message_id, timestamp, body, Status.FAILED, None)
        raise UpstreamServerError(f"textus HTTP {resp.status}")

    def _record(self, lead_id, message_id, timestamp, body, status, textus_id):
        kwargs = {
            "lead_id": lead_id,
            "message_id": message_id,
            "timestamp": timestamp,
            "direction": Direction.OUTBOUND,
            "body": body,
            "status": status,
        }
        if textus_id:
            kwargs["textus_message_id"] = textus_id
        Message(**kwargs).save()
