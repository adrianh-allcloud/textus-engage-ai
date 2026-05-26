"""Lead profile model — backs the `lead_profiles` DynamoDB table."""

import os

from pynamodb.attributes import MapAttribute, UnicodeAttribute
from pynamodb.indexes import AllProjection, GlobalSecondaryIndex
from pynamodb.models import Model

from lib.time import FlexibleUTCDateTimeAttribute as UTCDateTimeAttribute


class StatusIndex(GlobalSecondaryIndex):
    """GSI: query leads by qualification status, ordered by updated_at."""

    class Meta:
        index_name = "status-index"
        projection = AllProjection()

    status = UnicodeAttribute(hash_key=True)
    updated_at = UTCDateTimeAttribute(range_key=True)


class Lead(Model):
    """Lead profile.

    Status values: "MQL" | "SQL" | "SAL" | "DISQUALIFIED" (free-form string;
    business rules in callers).
    """

    class Meta:
        table_name = os.environ.get("LEAD_PROFILES_TABLE", "lead_profiles-placeholder")
        region = os.environ.get("AWS_REGION", "us-east-1")

    lead_id = UnicodeAttribute(hash_key=True)
    hubspot_vid = UnicodeAttribute(null=True)
    email = UnicodeAttribute(null=True)
    first_name = UnicodeAttribute(null=True)
    last_name = UnicodeAttribute(null=True)
    phone = UnicodeAttribute(null=True)
    company = UnicodeAttribute(null=True)
    status = UnicodeAttribute()
    source = UnicodeAttribute(null=True)
    created_at = UTCDateTimeAttribute(null=True)
    updated_at = UTCDateTimeAttribute()
    # enrichment_data stored as JSON string for backward-compat with raw-boto3
    # rows already in DynamoDB (MapAttribute would break deserialization of
    # existing rows that stored json.dumps output).
    enrichment_data = UnicodeAttribute(null=True)
    enrichment_status = UnicodeAttribute(null=True)
    qualification = MapAttribute(null=True)
    # Campaign attribution fields
    lead_source = UnicodeAttribute(null=True)
    utm_source = UnicodeAttribute(null=True)
    utm_medium = UnicodeAttribute(null=True)
    utm_campaign = UnicodeAttribute(null=True)
    utm_content = UnicodeAttribute(null=True)
    utm_term = UnicodeAttribute(null=True)
    # Raw payload for debugging
    raw_hubspot_payload = UnicodeAttribute(null=True)

    status_index = StatusIndex()
