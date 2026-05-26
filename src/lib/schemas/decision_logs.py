"""DecisionLog model — backs the `decision_logs` DynamoDB table (PITR audit trail)."""

import os

from pynamodb.attributes import MapAttribute, UnicodeAttribute
from pynamodb.models import Model


class DecisionLog(Model):
    class Meta:
        table_name = os.environ.get("DECISION_LOGS_TABLE", "decision_logs-placeholder")
        region = os.environ.get("AWS_REGION", "us-east-1")

    lead_id = UnicodeAttribute(hash_key=True)
    timestamp = UnicodeAttribute(range_key=True)
    actor = UnicodeAttribute()
    decision = UnicodeAttribute()
    rationale = UnicodeAttribute(null=True)
    metadata = MapAttribute(null=True)
