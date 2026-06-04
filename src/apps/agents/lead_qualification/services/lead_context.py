"""Read the current lead's profile + recent conversation directly from DynamoDB.

Agent-owned: the agent container already has DynamoDB access (agent.py loads the
profile and history into the system prompt), so the `get_lead_context` tool reads
in-process rather than calling the API. No extra network hop, no credentials —
the read carries no upstream secrets, so there's nothing to gain from the API
boundary that the write tools keep.
"""

from lib.schemas.leads import Lead
from lib.schemas.messages import Message

DEFAULT_MESSAGE_LIMIT = 20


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
        return {
            "lead_id": lead_id,
            "profile": {
                "first_name": lead.first_name,
                "last_name": lead.last_name,
                "email": lead.email,
                "status": lead.status,
            },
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
