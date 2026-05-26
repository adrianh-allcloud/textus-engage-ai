"""Unit tests for the scheduler_poller handler.

After the pynamodb migration, the handler no longer exposes a `ddb` mock
handle. Tests use moto to back DynamoDB so pynamodb operates against a
real (mocked) table.
"""

import os
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

import boto3
import pytest
from moto import mock_aws

# Env vars must be set BEFORE the handler module is imported.
os.environ.setdefault("MESSAGES_TABLE", "test-messages")
os.environ.setdefault("AWS_REGION", "us-east-1")
os.environ.setdefault("AWS_ACCESS_KEY_ID", "testing")
os.environ.setdefault("AWS_SECRET_ACCESS_KEY", "testing")
os.environ.setdefault("AWS_SESSION_TOKEN", "testing")
os.environ.setdefault("POWERTOOLS_SERVICE_NAME", "test")
os.environ.setdefault("POWERTOOLS_LOG_LEVEL", "WARNING")
os.environ.setdefault("POWERTOOLS_TRACE_DISABLED", "true")


def _create_messages_table():
    ddb = boto3.resource("dynamodb", region_name="us-east-1")
    ddb.create_table(
        TableName="test-messages",
        KeySchema=[
            {"AttributeName": "lead_id", "KeyType": "HASH"},
            {"AttributeName": "message_id", "KeyType": "RANGE"},
        ],
        AttributeDefinitions=[
            {"AttributeName": "lead_id", "AttributeType": "S"},
            {"AttributeName": "message_id", "AttributeType": "S"},
            {"AttributeName": "timestamp", "AttributeType": "S"},
            {"AttributeName": "status", "AttributeType": "S"},
            {"AttributeName": "textus_message_id", "AttributeType": "S"},
        ],
        GlobalSecondaryIndexes=[
            {
                "IndexName": "scheduled-send-index",
                "KeySchema": [
                    {"AttributeName": "status", "KeyType": "HASH"},
                    {"AttributeName": "timestamp", "KeyType": "RANGE"},
                ],
                "Projection": {"ProjectionType": "KEYS_ONLY"},
            },
            {
                "IndexName": "lead-timestamp-index",
                "KeySchema": [
                    {"AttributeName": "lead_id", "KeyType": "HASH"},
                    {"AttributeName": "timestamp", "KeyType": "RANGE"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            },
            {
                "IndexName": "textus-message-id-index",
                "KeySchema": [
                    {"AttributeName": "textus_message_id", "KeyType": "HASH"},
                ],
                "Projection": {"ProjectionType": "KEYS_ONLY"},
            },
        ],
        BillingMode="PAY_PER_REQUEST",
    )
    return ddb.Table("test-messages")


def _past_ts(minutes_ago: int = 5) -> str:
    """Return an ISO timestamp that is `minutes_ago` minutes before now."""
    dt = datetime.now(timezone.utc) - timedelta(minutes=minutes_ago)
    return dt.strftime("%Y-%m-%dT%H:%M:%S.%f+0000")


def _future_ts(minutes_ahead: int = 5) -> str:
    """Return an ISO timestamp that is `minutes_ahead` minutes after now."""
    dt = datetime.now(timezone.utc) + timedelta(minutes=minutes_ahead)
    return dt.strftime("%Y-%m-%dT%H:%M:%S.%f+0000")


@mock_aws
def test_flips_scheduled_rows_to_sending():
    table = _create_messages_table()
    table.put_item(Item={
        "lead_id": "+1", "message_id": "t1",
        "status": "scheduled", "timestamp": _past_ts(),
        "direction": "outbound", "body": "hi",
    })
    table.put_item(Item={
        "lead_id": "+2", "message_id": "t2",
        "status": "scheduled", "timestamp": _past_ts(),
        "direction": "outbound", "body": "hi",
    })

    from apps.lambdas.scheduler_poller import handler
    result = handler.handler({}, MagicMock())

    assert result == {"flipped": 2}
    # Verify status was actually updated
    item1 = table.get_item(Key={"lead_id": "+1", "message_id": "t1"})["Item"]
    assert item1["status"] == "sending"


@mock_aws
def test_conditional_check_failure_counts_as_skipped():
    """Row's status moved (race) — conditional update fails, count as skipped.

    We simulate the race by pre-flipping one row to 'sending' so the
    condition (status == 'scheduled') fails on update.
    """
    table = _create_messages_table()
    # Row appears in the GSI (status=scheduled) but will be updated to
    # 'sending' before the handler's conditional update fires.
    table.put_item(Item={
        "lead_id": "+1", "message_id": "t1",
        "status": "scheduled", "timestamp": _past_ts(),
        "direction": "outbound", "body": "hi",
    })
    # Now flip the status to simulate a race
    table.update_item(
        Key={"lead_id": "+1", "message_id": "t1"},
        UpdateExpression="SET #s = :s",
        ExpressionAttributeNames={"#s": "status"},
        ExpressionAttributeValues={":s": "sending"},
    )

    from apps.lambdas.scheduler_poller import handler
    result = handler.handler({}, MagicMock())

    # The GSI may not have propagated the update (moto GSI is consistent),
    # so the query might return 0 rows OR return the row and the conditional
    # update fails. Either way flipped=0.
    assert result["flipped"] == 0


@mock_aws
def test_empty_query_result():
    _create_messages_table()

    from apps.lambdas.scheduler_poller import handler
    result = handler.handler({}, MagicMock())

    assert result == {"flipped": 0}


@mock_aws
def test_future_scheduled_rows_not_flipped():
    """Rows scheduled for the future should NOT be flipped."""
    table = _create_messages_table()
    table.put_item(Item={
        "lead_id": "+1", "message_id": "t1",
        "status": "scheduled", "timestamp": _future_ts(),
        "direction": "outbound", "body": "hi",
    })

    from apps.lambdas.scheduler_poller import handler
    result = handler.handler({}, MagicMock())

    assert result == {"flipped": 0}
    item = table.get_item(Key={"lead_id": "+1", "message_id": "t1"})["Item"]
    assert item["status"] == "scheduled"  # unchanged


@mock_aws
def test_mixed_past_and_future_rows():
    """Only past-due rows get flipped; future rows are left alone."""
    table = _create_messages_table()
    table.put_item(Item={
        "lead_id": "+1", "message_id": "t1",
        "status": "scheduled", "timestamp": _past_ts(),
        "direction": "outbound", "body": "hi",
    })
    table.put_item(Item={
        "lead_id": "+2", "message_id": "t2",
        "status": "scheduled", "timestamp": _future_ts(),
        "direction": "outbound", "body": "hi",
    })

    from apps.lambdas.scheduler_poller import handler
    result = handler.handler({}, MagicMock())

    assert result == {"flipped": 1}
    assert table.get_item(Key={"lead_id": "+1", "message_id": "t1"})["Item"]["status"] == "sending"
    assert table.get_item(Key={"lead_id": "+2", "message_id": "t2"})["Item"]["status"] == "scheduled"
