"""Tests for the lead-qualification agent's Strands tools.

`schedule_message`, `get_lead_context`, and `update_hubspot` are custom to this
project; `current_time` and `calculator` come from `strands_tools` and are not
tested here. There is no synchronous send tool — SMS sending is isolated to the
stream-triggered dispatch lambda.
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


def _seed_lead(aws_env, lead_id="+15551234567"):
    """Seed a Lead + two Messages (one inbound, one outbound) directly in moto."""
    aws_env["lead_profiles"].put_item(Item={
        "lead_id": lead_id,
        "first_name": "Test",
        "last_name": "Lead",
        "email": "test@example.com",
        "status": "MQL",
        "updated_at": "2026-01-01T00:00:00.000000+0000",
    })
    aws_env["messages"].put_item(Item={
        "lead_id": lead_id,
        "message_id": "msg-001",
        "timestamp": "2026-01-01T10:00:00.000000+0000",
        "direction": "inbound",
        "status": "received",
        "body": "Hello, I'm interested",
    })
    aws_env["messages"].put_item(Item={
        "lead_id": lead_id,
        "message_id": "msg-002",
        "timestamp": "2026-01-01T10:01:00.000000+0000",
        "direction": "outbound",
        "status": "sent",
        "body": "Thanks for reaching out!",
    })


def test_get_lead_context_reads_dynamodb_in_process(aws_env):
    """get_lead_context reads the bound lead's profile + history directly from
    DynamoDB — no HTTP hop to the API."""
    _seed_lead(aws_env)
    tools = _build_http_tools(lead_id="+15551234567")
    get_lead_context = tools["get_lead_context"]

    # No httpx mock: a network call would fail. The read must be in-process.
    with mock.patch("httpx.get", side_effect=AssertionError("must not call the API")):
        result = get_lead_context()  # no lead_id argument

    data = json.loads(result)
    assert data["lead_id"] == "+15551234567"
    assert data["profile"]["email"] == "test@example.com"
    assert data["profile"]["status"] == "MQL"
    # recent_messages returned oldest-first (chronological)
    assert [m["body"] for m in data["recent_messages"]] == [
        "Hello, I'm interested",
        "Thanks for reaching out!",
    ]


def test_get_lead_context_takes_no_lead_id_parameter(aws_env):
    """The tool spec exposes no `lead_id` input — it's bound, not requested."""
    tools = _build_http_tools(lead_id="+15551234567")
    get_lead_context = tools["get_lead_context"]
    spec = get_lead_context.tool_spec
    props = spec["inputSchema"]["json"].get("properties", {})
    assert "lead_id" not in props


def test_get_lead_context_returns_error_string_for_unknown_lead(aws_env):
    """No Lead row → a sanitized error string, not an exception."""
    tools = _build_http_tools(lead_id="+19998887777")
    get_lead_context = tools["get_lead_context"]

    result = get_lead_context()

    assert "error" in result
    assert "not found" in result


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
    assert "crm/update-hubspot" in call_args[0][0]
    sent_json = call_args[1]["json"]
    assert sent_json["hubspot_vid"] == "12345"
    assert sent_json["properties"] == {"lead_status": "SQL"}
    assert call_args[1]["headers"]["X-API-Key"] == "test-key-abc"
    assert result == "ok"


def test_send_sms_tool_is_not_registered(aws_env):
    """SMS sending is isolated to the dispatch lambda — the agent has no send tool."""
    tools = _build_http_tools(lead_id="+15551234567")
    assert "send_sms" not in tools


# ---------------------------------------------------------------------------
# Knowledge-base tool tests (mock the bedrock-agent-runtime client)
# ---------------------------------------------------------------------------


def _get_kb_tool():
    from apps.agents.lead_qualification.tools import build_tools

    tools = build_tools(lead_id="+15551234567")
    for t in tools:
        if getattr(t, "tool_name", None) == "search_knowledge_base":
            return t
    raise AssertionError("search_knowledge_base tool missing from build_tools()")


def _patch_kb_client(retrieve_return=None, side_effect=None):
    fake = mock.Mock()
    if side_effect is not None:
        fake.retrieve.side_effect = side_effect
    else:
        fake.retrieve.return_value = retrieve_return
    return mock.patch(
        "apps.agents.lead_qualification.tools._bedrock_agent_runtime_client",
        return_value=fake,
    ), fake


def test_search_kb_returns_formatted_chunks(aws_env, monkeypatch):
    monkeypatch.setenv("KNOWLEDGE_BASE_ID", "KB123")
    tool = _get_kb_tool()
    retrieve_return = {
        "retrievalResults": [
            {
                "content": {"text": "10DLC is 10-digit long code. Source: https://docs.textus.com/x"},
                "location": {"s3Location": {"uri": "s3://kb/textus-docs/10dlc.md"}},
            }
        ]
    }
    patcher, fake = _patch_kb_client(retrieve_return=retrieve_return)
    with patcher:
        result = tool(query="what is 10DLC?")

    fake.retrieve.assert_called_once()
    kwargs = fake.retrieve.call_args[1]
    assert kwargs["knowledgeBaseId"] == "KB123"
    assert kwargs["retrievalQuery"] == {"text": "what is 10DLC?"}
    # Hierarchical chunking returns whole articles (~800-1400 tok each); 3 is
    # ample context for an SMS-length reply without bloating the Haiku turn.
    assert kwargs["retrievalConfiguration"]["vectorSearchConfiguration"]["numberOfResults"] == 3
    assert "10-digit long code" in result


def test_search_kb_empty_results(aws_env, monkeypatch):
    monkeypatch.setenv("KNOWLEDGE_BASE_ID", "KB123")
    tool = _get_kb_tool()
    patcher, _ = _patch_kb_client(retrieve_return={"retrievalResults": []})
    with patcher:
        result = tool(query="unrelated")
    assert result == "no relevant articles found"


def test_search_kb_client_error_returns_error_string(aws_env, monkeypatch):
    monkeypatch.setenv("KNOWLEDGE_BASE_ID", "KB123")
    tool = _get_kb_tool()
    patcher, _ = _patch_kb_client(side_effect=RuntimeError("boom"))
    with patcher:
        result = tool(query="anything")
    assert "error" in result and "unavailable" in result


def test_search_kb_logs_exception_but_hides_detail_from_llm(aws_env, monkeypatch, caplog):
    """The retrieve failure is logged server-side (for CloudWatch root-cause) but
    the LLM-facing string stays sanitized — no internal detail leaks through it."""
    import logging

    monkeypatch.setenv("KNOWLEDGE_BASE_ID", "KB123")
    tool = _get_kb_tool()
    patcher, _ = _patch_kb_client(side_effect=RuntimeError("boom-secret-detail"))
    with caplog.at_level(logging.ERROR):
        with patcher:
            result = tool(query="anything")

    # LLM never sees the underlying error detail...
    assert "boom-secret-detail" not in result
    assert "error" in result and "unavailable" in result
    # ...but it IS captured in logs for debugging.
    assert "boom-secret-detail" in caplog.text


def test_search_kb_missing_env_returns_error_string(aws_env, monkeypatch):
    monkeypatch.delenv("KNOWLEDGE_BASE_ID", raising=False)
    tool = _get_kb_tool()
    result = tool(query="anything")
    assert "error" in result and "unavailable" in result


# ---------------------------------------------------------------------------
# Enrichment surfacing — the ZoomInfo firmographics must reach the agent
# (curated, not the raw blob).
# ---------------------------------------------------------------------------

# Shape exactly as enrich_lead writes it (company-only match: person fields empty).
_ENRICHMENT_BLOB = json.dumps({
    "enrichment_source": "zoominfo",
    "enriched_at": "2026-06-15T19:01:39+00:00",
    "contact": {"jobTitle": "VP Engineering", "jobFunction": [], "managementLevel": ["VP-Level"]},
    "company": {
        "id": 405977961, "name": "AllCloud", "website": "www.allcloud.io",
        "domainList": ["allcloud.io"], "revenue": 152330, "employeeCount": 625,
        "city": "Denver", "state": "Colorado", "country": "United States", "ticker": "",
    },
})


def _curate():
    from apps.agents.lead_qualification.services.lead_context import curate_enrichment
    return curate_enrichment


def test_curate_enrichment_extracts_company_firmographics():
    out = _curate()(_ENRICHMENT_BLOB)
    assert out["company"]["name"] == "AllCloud"
    assert out["company"]["employee_count"] == 625
    assert out["company"]["revenue_thousands_usd"] == 152330
    assert out["company"]["location"] == "Denver, Colorado, United States"


def test_curate_enrichment_extracts_contact_role_and_drops_empties():
    out = _curate()(_ENRICHMENT_BLOB)
    assert out["contact"]["job_title"] == "VP Engineering"
    assert out["contact"]["management_level"] == ["VP-Level"]
    assert "job_function" not in out["contact"]  # empty list dropped


def test_curate_enrichment_empty_for_missing_unparseable_or_failed():
    curate = _curate()
    assert curate(None) == {}
    assert curate("") == {}
    assert curate("not json") == {}
    assert curate(json.dumps({"error": "ZoomInfo auth failed"})) == {}


def _seed_enriched_lead(aws_env, lead_id):
    aws_env["lead_profiles"].put_item(Item={
        "lead_id": lead_id,
        "first_name": "Sam",
        "status": "MQL",
        "updated_at": "2026-01-01T00:00:00.000000+0000",
        "enrichment_data": _ENRICHMENT_BLOB,
    })


def test_get_lead_context_surfaces_curated_enrichment(aws_env):
    _seed_enriched_lead(aws_env, "+15551112222")
    tools = _build_http_tools(lead_id="+15551112222")
    data = json.loads(tools["get_lead_context"]())
    assert data["profile"]["enrichment"]["company"]["name"] == "AllCloud"
    assert data["profile"]["enrichment"]["company"]["employee_count"] == 625


def test_profile_blurb_mentions_firmographics(aws_env):
    from apps.agents.lead_qualification import agent
    _seed_enriched_lead(aws_env, "+15553334444")
    blurb = agent._profile_blurb("+15553334444")
    assert "AllCloud" in blurb
    assert "625" in blurb
