"""Tests for the lead-qualification agent's Strands tools.

`schedule_message`, `get_lead_context`, `update_hubspot`, and `send_sms` are
custom to this project; `current_time` and `calculator` come from
`strands_tools` and are not tested here.
"""

import json
import os
import sys
import unittest.mock as mock
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

# Make `src/` importable as a package root for the agent code, which is
# packaged & shipped to AgentCore from there (not bundled as a Lambda).
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

os.environ.setdefault("AWS_REGION", "us-east-1")
os.environ.setdefault("API_BASE_URL", "https://test.example.com")


@pytest.fixture
def schedule_message(aws_env):
    """Build the agent's tools bound to a known lead and return the
    `schedule_message` tool. The Message model resolves its table name
    + region from os.environ at class-creation time; conftest sets
    MESSAGES_TABLE before tests run, so the model is bound to the moto
    table already.
    """
    from apps.agents.lead_qualification.tools import build_tools

    tools = build_tools(lead_id="+19998887777")
    for t in tools:
        if getattr(t, "tool_name", None) == "schedule_message":
            return t
    raise AssertionError("schedule_message tool missing from build_tools()")


def _read_only_row(messages_table, lead_id):
    items = messages_table.query(
        KeyConditionExpression="lead_id = :l",
        ExpressionAttributeValues={":l": lead_id},
    )["Items"]
    assert len(items) == 1
    return items[0]


def test_schedule_message_writes_outbound_scheduled_row(schedule_message, aws_env):
    when = datetime.now(timezone.utc) + timedelta(hours=2)
    when_iso = when.strftime("%Y-%m-%dT%H:%M:%S.%f+0000")

    result = schedule_message(body="Following up — still interested?", when_iso=when_iso)

    assert "scheduled for" in result
    row = _read_only_row(aws_env["messages"], "+19998887777")
    assert row["direction"] == "outbound"
    assert row["status"] == "scheduled"
    # For scheduled rows, timestamp IS the planned-send moment.
    assert row["timestamp"] == when_iso


def test_schedule_message_refuses_past_time(schedule_message, aws_env):
    past = datetime.now(timezone.utc) - timedelta(minutes=5)
    past_iso = past.strftime("%Y-%m-%dT%H:%M:%S.%f+0000")

    result = schedule_message(body="too late", when_iso=past_iso)

    assert "error" in result and "future" in result
    items = aws_env["messages"].query(
        KeyConditionExpression="lead_id = :l",
        ExpressionAttributeValues={":l": "+19998887777"},
    )["Items"]
    assert items == []  # no row was written


def test_schedule_message_accepts_z_and_offset_forms(schedule_message, aws_env):
    when = datetime.now(timezone.utc) + timedelta(hours=1)
    # Drop micros so the round-trip is exact, then express in `Z` form.
    when = when.replace(microsecond=0)
    z_form = when.strftime("%Y-%m-%dT%H:%M:%SZ")

    result = schedule_message(body="check back", when_iso=z_form)

    assert "scheduled for" in result
    row = _read_only_row(aws_env["messages"], "+19998887777")
    # Stored value is always the canonical +0000 form.
    assert row["timestamp"].endswith("+0000")


# ---------------------------------------------------------------------------
# HTTP tool tests (mock httpx; verify URL, headers, payload, return shape)
# ---------------------------------------------------------------------------


def _build_http_tools(lead_id: str) -> dict:
    """Build tools and index by tool_name."""
    from apps.agents.lead_qualification.tools import build_tools

    tools = build_tools(lead_id=lead_id)
    return {getattr(t, "tool_name", None): t for t in tools}


def _fake_api_key_response():
    """Patch _get_api_key to return a fixed test key."""
    return mock.patch(
        "apps.agents.lead_qualification.tools._get_api_key",
        return_value="test-key-abc",
    )


def test_get_lead_context_calls_correct_url_and_returns_json(aws_env):
    tools = _build_http_tools(lead_id="+15551234567")
    get_lead_context = tools["get_lead_context"]

    profile_data = {"lead_id": "+15551234567", "profile": {}, "recent_messages": []}
    mock_resp = mock.Mock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = profile_data

    with _fake_api_key_response():
        with mock.patch("httpx.get", return_value=mock_resp) as mock_get:
            result = get_lead_context(lead_id="+15551234567")

    mock_get.assert_called_once()
    call_kwargs = mock_get.call_args
    assert "tools/lead-context" in call_kwargs[0][0]
    assert call_kwargs[1]["params"] == {"lead_id": "+15551234567"}
    assert call_kwargs[1]["headers"]["X-API-Key"] == "test-key-abc"
    assert json.loads(result) == profile_data


def test_get_lead_context_returns_error_string_on_failure(aws_env):
    tools = _build_http_tools(lead_id="+15551234567")
    get_lead_context = tools["get_lead_context"]

    mock_resp = mock.Mock()
    mock_resp.status_code = 404

    with _fake_api_key_response():
        with mock.patch("httpx.get", return_value=mock_resp):
            result = get_lead_context(lead_id="+15551234567")

    assert "error" in result
    assert "404" in result


def test_update_hubspot_posts_correct_payload_and_returns_ok(aws_env):
    tools = _build_http_tools(lead_id="+15551234567")
    update_hubspot = tools["update_hubspot"]

    mock_resp = mock.Mock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"status": "ok", "vid": "12345"}

    with _fake_api_key_response():
        with mock.patch("httpx.post", return_value=mock_resp) as mock_post:
            result = update_hubspot(
                hubspot_vid="12345",
                properties={"lead_status": "SQL"},
            )

    mock_post.assert_called_once()
    call_args = mock_post.call_args
    assert "tools/update-hubspot" in call_args[0][0]
    sent_json = call_args[1]["json"]
    assert sent_json["hubspot_vid"] == "12345"
    assert sent_json["properties"] == {"lead_status": "SQL"}
    assert call_args[1]["headers"]["X-API-Key"] == "test-key-abc"
    assert result == "ok"


def test_send_sms_posts_correct_payload_and_returns_message_id(aws_env):
    tools = _build_http_tools(lead_id="+15551234567")
    send_sms = tools["send_sms"]

    mock_resp = mock.Mock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "status": "ok",
        "message_id": "msg-uuid-123",
        "textus_message_id": "textus-456",
    }

    with _fake_api_key_response():
        with mock.patch("httpx.post", return_value=mock_resp) as mock_post:
            result = send_sms(body="Hi, following up!")

    mock_post.assert_called_once()
    call_args = mock_post.call_args
    assert "tools/send-sms" in call_args[0][0]
    sent_json = call_args[1]["json"]
    assert sent_json["lead_id"] == "+15551234567"
    assert sent_json["body"] == "Hi, following up!"
    assert call_args[1]["headers"]["X-API-Key"] == "test-key-abc"
    assert "msg-uuid-123" in result
    assert "textus-456" in result
