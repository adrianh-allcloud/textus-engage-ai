"""Session model — backs the `sessions` DynamoDB table.

Status values: "active" | "qualified" | "disqualified" | "expired".
TTL is enforced by DynamoDB's built-in TTL (epoch seconds).
"""

import os

from pynamodb.attributes import NumberAttribute, UnicodeAttribute
from pynamodb.indexes import AllProjection, GlobalSecondaryIndex
from pynamodb.models import Model

from lib.time import FlexibleUTCDateTimeAttribute as UTCDateTimeAttribute


class LeadIndex(GlobalSecondaryIndex):
    """GSI: look up sessions by lead_id."""

    class Meta:
        index_name = "lead-index"
        projection = AllProjection()

    lead_id = UnicodeAttribute(hash_key=True)


class Session(Model):
    class Meta:
        table_name = os.environ.get("SESSIONS_TABLE", "sessions-placeholder")
        region = os.environ.get("AWS_REGION", "us-east-1")

    session_id = UnicodeAttribute(hash_key=True)
    lead_id = UnicodeAttribute()
    status = UnicodeAttribute()
    started_at = UTCDateTimeAttribute(null=True)
    last_activity = UnicodeAttribute(null=True)
    last_msg_at = UTCDateTimeAttribute(null=True)
    ttl = NumberAttribute(null=True)

    lead_index = LeadIndex()
