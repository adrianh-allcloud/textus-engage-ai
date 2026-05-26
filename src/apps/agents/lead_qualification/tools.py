"""Strands tool definitions for the lead-qualification agent."""

import json
import os
import time
import uuid
from datetime import datetime, timezone

import boto3
import httpx
from strands import tool
from strands_tools import calculator, current_time

from lib.enums import Direction, Status
from lib.schemas.messages import Message
from lib.time import parse_iso, to_iso

_API_BASE_URL = os.environ.get("API_BASE_URL", "")

# In-process cache of the agent_api_key. AgentCore containers may run for hours;
# without this we'd hit Secrets Manager on every tool call (Pylance flagged this
# as a real cost+latency issue). 5-minute TTL matches lib.secrets' Powertools cache.
_API_KEY_TTL_SECONDS = 300
_api_key_cache: dict = {"value": None, "fetched_at": 0.0}


def _get_api_key() -> str:
    """Cached 5-minute in-process fetch; uses boto3 directly — AgentCore container lacks Powertools."""
    now = time.monotonic()
    if _api_key_cache["value"] and now - _api_key_cache["fetched_at"] < _API_KEY_TTL_SECONDS:
        return _api_key_cache["value"]

    secrets_name = os.environ["SECRETS_NAME"]
    client = boto3.client("secretsmanager")
    response = client.get_secret_value(SecretId=secrets_name)
    secret = json.loads(response["SecretString"])
    _api_key_cache["value"] = secret["agent_api_key"]
    _api_key_cache["fetched_at"] = now
    return _api_key_cache["value"]


def _api_headers() -> dict:
    return {"X-API-Key": _get_api_key(), "Content-Type": "application/json"}


def build_tools(lead_id: str) -> list:
    """`schedule_message` and `send_sms` are closures bound to `lead_id`."""

    @tool
    def schedule_message(body: str, when_iso: str) -> str:
        """Schedule a follow-up SMS to send at a future moment.

        Use this for nudges like "I'll check back tomorrow morning" rather
        than relying on the lead to re-engage on their own. The reply to
        the current inbound message is sent automatically as the agent's
        final text — do NOT call this tool to send an immediate reply.

        Args:
            body: The SMS text.
            when_iso: Absolute send time in ISO-8601 UTC. Call `current_time`
                first and reason about the offset from there; don't guess.
        """
        try:
            when = parse_iso(when_iso)
        except ValueError as e:
            return f"error: could not parse when_iso ({e})"
        if when <= datetime.now(timezone.utc):
            return "error: when_iso must be in the future"

        ts = to_iso(when)
        message_id = str(uuid.uuid4())
        Message(
            lead_id=lead_id,
            message_id=message_id,
            timestamp=ts,
            direction=Direction.OUTBOUND,
            status=Status.SCHEDULED,
            body=body,
        ).save()
        return f"scheduled for {ts} (message_id={message_id})"

    @tool
    def get_lead_context(lead_id: str) -> str:
        """Fetch the lead's profile and recent conversation history from the API."""
        resp = httpx.get(
            f"{_API_BASE_URL}/tools/lead-context",
            params={"lead_id": lead_id},
            headers=_api_headers(),
            timeout=10.0,
        )
        if resp.status_code != 200:
            return f"error: lead-context fetch failed ({resp.status_code})"
        return json.dumps(resp.json())

    @tool
    def update_hubspot(hubspot_vid: str, properties: dict) -> str:
        """Update HubSpot contact properties (lead_status, qualification_notes, etc.)."""
        resp = httpx.post(
            f"{_API_BASE_URL}/tools/update-hubspot",
            json={"hubspot_vid": hubspot_vid, "properties": properties},
            headers=_api_headers(),
            timeout=15.0,
        )
        if resp.status_code != 200:
            # Don't echo resp.text — may contain PII or upstream stack traces
            # that end up in CloudWatch logs verbatim via the LLM result.
            return f"error: update-hubspot failed (HTTP {resp.status_code})"
        return "ok"

    @tool
    def send_sms(body: str) -> str:
        """Send an SMS to the lead SYNCHRONOUSLY (returns the TextUs message_id).
        Use this when you need immediate confirmation of delivery. For normal
        replies, prefer letting the agent's final text be sent automatically."""
        resp = httpx.post(
            f"{_API_BASE_URL}/tools/send-sms",
            json={"lead_id": lead_id, "body": body},
            headers=_api_headers(),
            timeout=20.0,
        )
        if resp.status_code != 200:
            return f"error: send-sms failed (HTTP {resp.status_code})"
        data = resp.json()
        return f"sent (message_id={data['message_id']}, textus_id={data.get('textus_message_id', '')})"

    return [schedule_message, get_lead_context, update_hubspot, send_sms, current_time, calculator]
