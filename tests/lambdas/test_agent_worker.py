"""Unit tests for the agent_worker Lambda."""

import os
from unittest.mock import MagicMock

import pytest

# Env vars must be set BEFORE the handler module is imported.
os.environ.setdefault("MESSAGES_TABLE", "test-messages")
os.environ.setdefault("AWS_REGION", "us-east-1")
os.environ.setdefault(
    "AGENTCORE_RUNTIME_ARN",
    "arn:aws:bedrock-agentcore:us-east-1:111111111111:runtime/test",
)


def _event(
    lead_id: str = "+15551234567",
    message_id: str = "inbound-uuid",
    body: str = "hey there",
    timestamp: str = "2026-05-12T00:00:00.000000+0000",
) -> dict:
    return {
        "lead_id": lead_id,
        "message_id": message_id,
        "message": body,
        "timestamp": timestamp,
    }


def test_handler_invokes_agentcore_with_payload(monkeypatch):
    """Happy path: AgentCore is called with the full payload, no DDB
    contention so cancel-pending is a no-op."""
    from apps.lambdas.agent_worker import handler

    fake_invoke = MagicMock(return_value={"statusCode": 200})
    monkeypatch.setattr(handler.agentcore, "invoke_agent_runtime", fake_invoke)
    monkeypatch.setattr(handler, "_cancel_pending", MagicMock())

    result = handler.handler(_event(), MagicMock())

    assert result == {"status": "ok", "lead_id": "+15551234567"}
    fake_invoke.assert_called_once()
    kwargs = fake_invoke.call_args.kwargs
    assert kwargs["agentRuntimeArn"] == os.environ["AGENTCORE_RUNTIME_ARN"]
    assert kwargs["qualifier"] == "DEFAULT"


def test_cancel_runs_before_agent_invoke(monkeypatch, aws_env):
    """Regression: a row the agent schedules during invoke_agent_runtime
    must survive. Cancel of stale `status=scheduled` rows has to happen
    BEFORE the synchronous agent call, not after, or the schedule_message
    tool's write gets immediately cancelled."""
    from apps.lambdas.agent_worker import handler
    from lib.enums import Direction, Status
    from lib.schemas.messages import Message

    lead_id = "+15551234567"

    # Stale scheduled follow-up from a prior turn — should get cancelled.
    Message(
        lead_id=lead_id,
        message_id="stale-uuid",
        timestamp="2026-05-12T18:00:00.000000+0000",
        direction=Direction.OUTBOUND,
        status=Status.SCHEDULED,
        body="stale follow-up",
    ).save()

    # Simulate the agent's schedule_message tool writing a fresh row
    # mid-invocation. This is what would get wiped if cancel ran after.
    def fake_invoke(*, agentRuntimeArn, qualifier, payload):
        Message(
            lead_id=lead_id,
            message_id="fresh-uuid",
            timestamp="2026-05-13T10:00:00.000000+0000",
            direction=Direction.OUTBOUND,
            status=Status.SCHEDULED,
            body="new follow-up from agent",
        ).save()
        return {"statusCode": 200}

    monkeypatch.setattr(handler.agentcore, "invoke_agent_runtime", fake_invoke)

    handler.handler(_event(lead_id=lead_id), MagicMock())

    stale = Message.get(lead_id, "stale-uuid")
    fresh = Message.get(lead_id, "fresh-uuid")
    assert stale.status == Status.CANCELLED
    assert fresh.status == Status.SCHEDULED
