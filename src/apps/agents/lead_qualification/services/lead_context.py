"""Read the current lead's profile + recent conversation directly from DynamoDB.

Agent-owned: the agent container already has DynamoDB access (agent.py loads the
profile and history into the system prompt), so the `get_lead_context` tool reads
in-process rather than calling the API. No extra network hop, no credentials —
the read carries no upstream secrets, so there's nothing to gain from the API
boundary that the write tools keep.
"""

import json

from lib.schemas.leads import Lead
from lib.schemas.messages import Message

DEFAULT_MESSAGE_LIMIT = 20


def _clean(value):
    """Drop ZoomInfo's empty sentinels ("" and []); keep real values."""
    if isinstance(value, list):
        value = [v for v in value if v]
        return value or None
    return value or None


def curate_enrichment(raw: "str | None") -> dict:
    """Distill the stored ZoomInfo enrichment blob into the few firmographic
    fields useful for qualifying a lead.

    Returns {} when there's nothing usable — missing, unparseable, or a
    failed/skipped enrichment (whose blob has no company/contact). ZoomInfo's
    `revenue` field is in thousands of USD, reflected in the key name.
    """
    if not raw:
        return {}
    try:
        data = json.loads(raw)
    except (TypeError, ValueError):
        return {}
    if not isinstance(data, dict):
        return {}

    out: dict = {}

    company = data.get("company") or {}
    if isinstance(company, dict):
        location = ", ".join(
            p for p in (company.get("city"), company.get("state"), company.get("country")) if p
        )
        view = {
            "name": company.get("name"),
            "employee_count": company.get("employeeCount"),
            "revenue_thousands_usd": company.get("revenue"),
            "website": company.get("website"),
            "location": location or None,
        }
        view = {k: v for k, v in view.items() if v}
        if view:
            out["company"] = view

    contact = data.get("contact") or {}
    if isinstance(contact, dict):
        view = {
            "job_title": _clean(contact.get("jobTitle")),
            "job_function": _clean(contact.get("jobFunction")),
            "management_level": _clean(contact.get("managementLevel")),
        }
        view = {k: v for k, v in view.items() if v}
        if view:
            out["contact"] = view

    return out


class LeadNotFound(Exception):
    """No Lead row exists for the given id."""


class LeadContextService:
    """No injected dependencies — pynamodb resolves table names from os.environ."""

    def fetch(self, lead_id: str, *, message_limit: int = DEFAULT_MESSAGE_LIMIT) -> dict:
        try:
            lead = Lead.get(lead_id)
        except Lead.DoesNotExist as e:
            raise LeadNotFound(lead_id) from e

        messages = list(
            Message.lead_timestamp_index.query(
                lead_id, scan_index_forward=False, limit=message_limit
            )
        )
        profile = {
            "first_name": lead.first_name,
            "last_name": lead.last_name,
            "email": lead.email,
            "status": lead.status,
        }
        enrichment = curate_enrichment(lead.enrichment_data)
        if enrichment:
            profile["enrichment"] = enrichment

        return {
            "lead_id": lead_id,
            "profile": profile,
            # oldest-first so the LLM reads the exchange chronologically
            "recent_messages": [
                {
                    "message_id": m.message_id,
                    "direction": m.direction,
                    "status": m.status,
                    "body": m.body,
                    "timestamp": m.timestamp,
                }
                for m in reversed(messages)
            ],
        }
