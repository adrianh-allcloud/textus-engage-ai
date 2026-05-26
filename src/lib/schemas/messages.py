"""Message model — backs the `messages` DynamoDB table.

`timestamp` is polymorphic: received-time for inbound, planned-send for scheduled,
actual-send for sent/delivered (dispatcher overwrites on successful TextUs call).
`message_id` is an opaque UUID4, distinct from `textus_message_id` (TextUs's external id).
"""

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

    # Composite primary key. `message_id` is opaque (UUID4) so it stays
    # stable across attribute updates — `timestamp` is mutable and lives
    # on the lead-timestamp-index GSI sort key. Note: NOT the same as
    # `textus_message_id` (TextUs's external id, captured below).
    lead_id = UnicodeAttribute(hash_key=True)
    message_id = UnicodeAttribute(range_key=True, default=lambda: str(uuid.uuid4()))

    # Event time — polymorphic by status: planned-send for scheduled rows,
    # actual-send for sent/delivered, received for inbound. Stored as a
    # +0000-formatted string (see lib.time) so it sorts and
    # parses identically with pynamodb UTCDateTimeAttribute values
    # (e.g., entries of next_schedules below).
    timestamp = UnicodeAttribute()

    # Core
    direction = UnicodeAttribute()  # see lib.enums.Direction
    status = UnicodeAttribute()  # see lib.enums.Status
    body = UnicodeAttribute()

    # Outbound recurrence — list of future planned-send timestamps. Each
    # send pops the head off; the dispatcher writes a fresh row for it
    # with timestamp = that planned moment.
    next_schedules = ListAttribute(of=UTCDateTimeAttribute, null=True)

    # Send result
    textus_message_id = UnicodeAttribute(null=True)
    failure_reason = UnicodeAttribute(null=True)

    # Inbound metadata (passed through from TextUs webhook).
    # Note: TextUs's message id is stored in `textus_message_id` (set above),
    # symmetric with outbound rows. Inbound-only fields below capture the
    # additional webhook context the agent may use.
    raw_payload = UnicodeAttribute(null=True)
    conversation_slug = UnicodeAttribute(null=True)
    contact_id = UnicodeAttribute(null=True)
    contact_name = UnicodeAttribute(null=True)
    action = UnicodeAttribute(null=True)

    # GSI declarations (actual indexes are created in terraform/dynamodb.tf)
    scheduled_send_index = ScheduledSendIndex()
    textus_message_id_index = TextusMessageIdIndex()
    lead_timestamp_index = LeadTimestampIndex()
