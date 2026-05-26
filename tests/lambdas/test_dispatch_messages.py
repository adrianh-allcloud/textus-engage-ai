"""Unit tests for the dispatch_messages handler.

These tests don't hit AWS — they verify routing logic by mocking the
external calls (TextUs HTTP, agent-worker Lambda invoke, DynamoDB).
"""

import json
import os
from unittest.mock import MagicMock

import pytest

# Env vars must be set BEFORE the handler module is imported.
os.environ.setdefault("MESSAGES_TABLE", "test-messages")
os.environ.setdefault("AWS_REGION", "us-east-1")
os.environ.setdefault("AGENT_WORKER_FUNCTION", "test-agent-worker")
os.environ.setdefault("SECRETS_NAME", "test/api-keys")


def _ddb_stream_record(
    direction: str,
    status: str,
    lead_id: str = "+15551234567",
    message_id: str = "00000000-0000-0000-0000-000000000001",
    timestamp: str = "2026-05-12T00:00:00.000000+0000",
    body: str = "hi",
    sequence_number: str = "12345",
) -> dict:
    """Build a raw DDB stream record as delivered directly to the Lambda."""
    return {
        "eventID": f"e-{sequence_number}",
        "eventName": "MODIFY",
        "eventSource": "aws:dynamodb",
        "dynamodb": {
            "SequenceNumber": sequence_number,
            "NewImage": {
                "lead_id": {"S": lead_id},
                "message_id": {"S": message_id},
                "timestamp": {"S": timestamp},
                "direction": {"S": direction},
                "status": {"S": status},
                "body": {"S": body},
            },
        },
    }


def _ddb_event(records: list[dict]) -> dict:
    """Wrap records in the event shape Lambda receives from a DDB stream ESM."""
    return {"Records": records}


def test_ignores_non_actionable_status(monkeypatch):
    """A row with status=sent (not sending) should not trigger TextUs."""
    from apps.lambdas.dispatch_messages import handler

    fake_send = MagicMock()
    fake_invoke = MagicMock()
    monkeypatch.setattr(handler, "_send_outbound", fake_send)
    monkeypatch.setattr(handler, "_route_inbound", fake_invoke)

    event = _ddb_event([_ddb_stream_record("outbound", "sent")])
    result = handler.handler(event, MagicMock())

    fake_send.assert_not_called()
    fake_invoke.assert_not_called()
    assert result == {"batchItemFailures": []}


def test_outbound_sending_routes_to_textus(monkeypatch):
    from apps.lambdas.dispatch_messages import handler

    fake_send = MagicMock()
    monkeypatch.setattr(handler, "_send_outbound", fake_send)

    event = _ddb_event([_ddb_stream_record("outbound", "sending")])
    result = handler.handler(event, MagicMock())

    fake_send.assert_called_once()
    assert result == {"batchItemFailures": []}


def test_inbound_received_routes_to_agentcore(monkeypatch):
    from apps.lambdas.dispatch_messages import handler

    fake_route = MagicMock()
    monkeypatch.setattr(handler, "_route_inbound", fake_route)

    event = _ddb_event([_ddb_stream_record("inbound", "received")])
    result = handler.handler(event, MagicMock())

    fake_route.assert_called_once()
    assert result == {"batchItemFailures": []}


def test_route_inbound_fires_async_worker_invoke(monkeypatch):
    """Dispatcher must `lambda.invoke(InvocationType='Event', ...)` the
    agent worker — not call AgentCore directly — so the DDB stream stays
    unblocked by the slow synchronous Bedrock call."""
    from apps.lambdas.dispatch_messages import handler

    fake_invoke = MagicMock(return_value={"StatusCode": 202})
    monkeypatch.setattr(handler.lambda_client, "invoke", fake_invoke)

    event = _ddb_event([_ddb_stream_record(
        "inbound", "received",
        lead_id="+15551234567",
        message_id="inbound-uuid",
        body="hey there",
        timestamp="2026-05-12T00:00:00.000000+0000",
    )])
    result = handler.handler(event, MagicMock())

    assert result == {"batchItemFailures": []}
    fake_invoke.assert_called_once()
    kwargs = fake_invoke.call_args.kwargs
    assert kwargs["FunctionName"] == "test-agent-worker"
    assert kwargs["InvocationType"] == "Event"
    payload = json.loads(kwargs["Payload"].decode("utf-8"))
    assert payload == {
        "lead_id": "+15551234567",
        "message_id": "inbound-uuid",
        "message": "hey there",
        "timestamp": "2026-05-12T00:00:00.000000+0000",
    }


def test_remove_event_is_ignored(monkeypatch):
    from apps.lambdas.dispatch_messages import handler

    fake_send = MagicMock()
    fake_route = MagicMock()
    monkeypatch.setattr(handler, "_send_outbound", fake_send)
    monkeypatch.setattr(handler, "_route_inbound", fake_route)

    rec = _ddb_stream_record("outbound", "sending")
    rec["eventName"] = "REMOVE"
    event = _ddb_event([rec])
    result = handler.handler(event, MagicMock())

    fake_send.assert_not_called()
    fake_route.assert_not_called()
    assert result == {"batchItemFailures": []}


def test_failure_reports_batch_item_failure(monkeypatch):
    """A failure in _process should appear in batchItemFailures keyed on SequenceNumber."""
    from apps.lambdas.dispatch_messages import handler

    monkeypatch.setattr(handler, "_send_outbound", MagicMock(side_effect=RuntimeError("boom")))

    event = _ddb_event([_ddb_stream_record("outbound", "sending", sequence_number="abc999")])
    result = handler.handler(event, MagicMock())

    assert result == {"batchItemFailures": [{"itemIdentifier": "abc999"}]}


