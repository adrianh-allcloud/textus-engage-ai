"""Message model — backs the `messages` DynamoDB table (see docs/implementation-notes.md)."""

import os
import uuid

from pynamodb.attributes import ListAttribute, UnicodeAttribute
from pynamodb.indexes import AllProjection, GlobalSecondaryIndex, KeysOnlyProjection
from pynamodb.models import Model

from lib.time import FlexibleUTCDateTimeAttribute as UTCDateTimeAttribute


class ScheduledSendIndex(GlobalSecondaryIndex):
    """GSI: status=scheduled rows ordered by timestamp (planned-send moment). Keys-only projection."""

    class Meta:
        index_name = "scheduled-send-index"
        projection = KeysOnlyProjection()

    status = UnicodeAttribute(hash_key=True)
    timestamp = UnicodeAttribute(range_key=True)


class TextusMessageIdIndex(GlobalSecondaryIndex):
    """GSI: sparse — only rows where textus_message_id is set (outbound after dispatch). Keys-only."""

    class Meta:
        index_name = "textus-message-id-index"
        projection = KeysOnlyProjection()

    textus_message_id = UnicodeAttribute(hash_key=True)


class LeadTimestampIndex(GlobalSecondaryIndex):
    """GSI: time-ordered conversation view per lead. ALL projection (agent reads body/status directly)."""

    class Meta:
        index_name = "lead-timestamp-index"
        projection = AllProjection()

    lead_id = UnicodeAttribute(hash_key=True)
    timestamp = UnicodeAttribute(range_key=True)


class Message(Model):
    """A single SMS message — inbound or outbound."""

    class Meta:
        table_name = os.environ.get("MESSAGES_TABLE", "messages-placeholder")
        region = os.environ.get("AWS_REGION", "us-east-1")

    # Composite primary key; message_id is an opaque UUID4 (see docs/implementation-notes.md).
    lead_id = UnicodeAttribute(hash_key=True)
    message_id = UnicodeAttribute(range_key=True, default=lambda: str(uuid.uuid4()))

    # Polymorphic event time, stored as +0000 string (see lib.time).
    timestamp = UnicodeAttribute()

    direction = UnicodeAttribute()  # see lib.enums.Direction
    status = UnicodeAttribute()  # see lib.enums.Status
    body = UnicodeAttribute()

    # Outbound recurrence — future planned-send timestamps; each send pops the head.
    next_schedules = ListAttribute(of=UTCDateTimeAttribute, null=True)

    # Send result
    textus_message_id = UnicodeAttribute(null=True)
    failure_reason = UnicodeAttribute(null=True)

    # Inbound metadata passed through from the TextUs webhook.
    raw_payload = UnicodeAttribute(null=True)
    conversation_slug = UnicodeAttribute(null=True)
    contact_id = UnicodeAttribute(null=True)
    contact_name = UnicodeAttribute(null=True)
    action = UnicodeAttribute(null=True)

    # GSI declarations (actual indexes are created in terraform/dynamodb.tf)
    scheduled_send_index = ScheduledSendIndex()
    textus_message_id_index = TextusMessageIdIndex()
    lead_timestamp_index = LeadTimestampIndex()
