"""Read-only service: Lead profile + recent messages from DynamoDB."""

from lib.schemas.leads import Lead
from lib.schemas.messages import Message
from ..models.lead import LeadContextResponse, LeadProfile, RecentMessage
from .exceptions import LeadNotFound

DEFAULT_MESSAGE_LIMIT = 20


class LeadContextService:
    """No dependencies — pynamodb resolves table names from os.environ at class-load time."""

    def fetch(self, lead_id: str, *, message_limit: int = DEFAULT_MESSAGE_LIMIT) -> "LeadContextResponse":
        try:
            lead = Lead.get(lead_id)
        except Lead.DoesNotExist:
            raise LeadNotFound(lead_id)

        messages = list(Message.lead_timestamp_index.query(
            lead_id, scan_index_forward=False, limit=message_limit
        ))

        return LeadContextResponse(
            lead_id=lead_id,
            profile=LeadProfile(
                first_name=lead.first_name,
                last_name=lead.last_name,
                email=lead.email,
                status=lead.status,
            ),
            recent_messages=[
                RecentMessage(
                    message_id=m.message_id,
                    direction=m.direction,
                    status=m.status,
                    body=m.body,
                    timestamp=m.timestamp,
                )
                for m in reversed(messages)
            ],
        )
