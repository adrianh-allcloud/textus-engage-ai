"""Strands tool definitions for the lead-qualification agent."""

import json
import logging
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

from apps.agents.lead_qualification.services.lead_context import (
    LeadContextService,
    LeadNotFound,
)

logger = logging.getLogger(__name__)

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


def _bedrock_agent_runtime_client():
    """Separate helper so tests can patch the client without touching boto3 global state."""
    return boto3.client("bedrock-agent-runtime")


@tool
def search_knowledge_base(query: str) -> str:
    """Search the TextUs knowledge base for facts to answer a lead's question.

    Call this BEFORE answering any factual question about the TextUs platform
    (features, setup, 10DLC / compliance, pricing nuance). Answer ONLY from what
    this returns. If it returns no useful results, defer to a human — never invent
    an answer.

    Args:
        query: A focused natural-language search query derived from the lead's question.
    """
    kb_id = os.environ.get("KNOWLEDGE_BASE_ID")
    if not kb_id:
        return "error: knowledge lookup unavailable"
    try:
        resp = _bedrock_agent_runtime_client().retrieve(
            knowledgeBaseId=kb_id,
            retrievalQuery={"text": query},
            retrievalConfiguration={"vectorSearchConfiguration": {"numberOfResults": 3}},
        )
    except Exception:
        # Log the real cause server-side for CloudWatch root-cause analysis, but
        # don't echo the exception back to the LLM — it can carry request IDs /
        # internal detail that would land in logs verbatim via the tool result.
        logger.exception("knowledge base retrieve failed (query=%r)", query)
        return "error: knowledge lookup unavailable"

    chunks = []
    for r in resp.get("retrievalResults", []):
        text = ((r.get("content") or {}).get("text") or "").strip()
        if text:
            chunks.append(text)
    if not chunks:
        return "no relevant articles found"
    return "\n\n---\n\n".join(chunks)


def build_tools(lead_id: str) -> list:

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
    def get_lead_context() -> str:
        """Fetch the current lead's profile and recent conversation history.

        The lead is fixed for this conversation — you do not (and cannot) choose
        which lead to look up; just call this with no arguments.
        """
        try:
            return json.dumps(LeadContextService().fetch(lead_id))
        except LeadNotFound:
            return f"error: lead {lead_id} not found"

    @tool
    def update_hubspot(hubspot_vid: str, properties: dict) -> str:
        """Update HubSpot contact properties (lead_status, qualification_notes, etc.)."""
        resp = httpx.post(
            f"{_API_BASE_URL}/crm/update-hubspot",
            json={"hubspot_vid": hubspot_vid, "properties": properties},
            headers=_api_headers(),
            timeout=15.0,
        )
        if resp.status_code != 200:
            return f"error: update-hubspot failed (HTTP {resp.status_code})"
        return "ok"

    return [
        schedule_message,
        get_lead_context,
        update_hubspot,
        search_knowledge_base,
        current_time,
        calculator,
    ]
