import os

os.environ.setdefault("MESSAGES_TABLE", "test-messages")
os.environ.setdefault("AWS_REGION", "us-east-1")

from datetime import datetime, timezone

from lib.enums import Direction, Status
from lib.schemas.messages import (
    LeadTimestampIndex,
    Message,
    ScheduledSendIndex,
    TextusMessageIdIndex,
)


def test_message_inbound_instantiates():
    msg = Message(
        lead_id="+15551234567",
        timestamp="2026-05-12T10:00:00.000000+0000",
        direction=Direction.INBOUND,
        status=Status.RECEIVED,
        body="hello",
    )
    assert msg.direction == "inbound"
    assert msg.status == "received"


def test_message_id_defaults_to_uuid():
    msg = Message(
        lead_id="+15551234567",
        timestamp="2026-05-12T10:00:00.000000+0000",
        direction=Direction.INBOUND,
        status=Status.RECEIVED,
        body="hello",
    )
    # uuid4() formatted string — 36 chars with 4 hyphens. Note this is
    # the internal `message_id`, NOT `textus_message_id` (TextUs's id).
    assert isinstance(msg.message_id, str)
    assert len(msg.message_id) == 36
    assert msg.message_id.count("-") == 4


def test_message_outbound_scheduled_with_next_schedules():
    t2 = datetime(2026, 5, 14, 9, 0, tzinfo=timezone.utc)
    msg = Message(
        lead_id="+15551234567",
        timestamp="2026-05-13T09:00:00.000000+0000",
        direction=Direction.OUTBOUND,
        status=Status.SCHEDULED,
        body="reminder 1 of 3",
        next_schedules=[t2],
    )
    assert msg.status == "scheduled"
    # For status=scheduled rows, `timestamp` IS the planned-send moment;
    # there is no separate scheduled_at column.
    assert msg.timestamp == "2026-05-13T09:00:00.000000+0000"
    assert msg.next_schedules == [t2]


def test_message_send_result_fields_default_none():
    msg = Message(
        lead_id="+15551234567",
        timestamp="2026-05-12T00:00:00.000000+0000",
        direction=Direction.OUTBOUND,
        status=Status.SENDING,
        body="hi",
    )
    assert msg.textus_message_id is None
    assert msg.failure_reason is None


def test_message_has_scheduled_send_index_gsi():
    assert hasattr(Message, "scheduled_send_index")
    assert ScheduledSendIndex.Meta.index_name == "scheduled-send-index"


def test_message_has_textus_message_id_index_gsi():
    assert hasattr(Message, "textus_message_id_index")
    assert TextusMessageIdIndex.Meta.index_name == "textus-message-id-index"


def test_message_has_lead_timestamp_index_gsi():
    assert hasattr(Message, "lead_timestamp_index")
    assert LeadTimestampIndex.Meta.index_name == "lead-timestamp-index"


def test_message_table_name_from_env():
    assert Message.Meta.table_name == "test-messages"
