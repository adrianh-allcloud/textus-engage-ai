"""Tests for /tools/lead-context, /tools/update-hubspot, /tools/send-sms."""

import json

import pytest

API_KEY_HEADER = {"X-API-Key": "test_agent_key_123"}


def test_tools_reject_missing_api_key(client):
    resp = client.get("/tools/lead-context", params={"lead_id": "+15551234567"})
    # FastAPI's Header(...) returns 422 if header is missing
    assert resp.status_code in (401, 422)


def test_tools_reject_wrong_api_key(client):
    resp = client.get(
        "/tools/lead-context",
        params={"lead_id": "+15551234567"},
        headers={"X-API-Key": "wrong"},
    )
    assert resp.status_code == 401


def test_lead_context_returns_assembled_profile(client, aws_env, seed_lead_data):
    """Happy path — fixture seeds a Lead + a few Messages."""
    resp = client.get(
        "/tools/lead-context",
        params={"lead_id": "+15551234567"},
        headers=API_KEY_HEADER,
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["lead_id"] == "+15551234567"
    assert "profile" in body
    assert "recent_messages" in body
    assert isinstance(body["recent_messages"], list)
    assert len(body["recent_messages"]) == 2


def test_lead_context_returns_404_for_unknown_lead(client, aws_env):
    resp = client.get(
        "/tools/lead-context",
        params={"lead_id": "+10000000000"},
        headers=API_KEY_HEADER,
    )
    assert resp.status_code == 404


def test_update_hubspot_calls_service(client, aws_env):
    """Override HubspotService; assert it's called with exact arguments."""
    from apps.api.main import app
    from apps.api.dependencies import get_hubspot_service

    class FakeHubspot:
        def __init__(self):
            self.calls = []

        def update_contact(self, vid, props):
            self.calls.append((vid, props))

    fake = FakeHubspot()
    app.dependency_overrides[get_hubspot_service] = lambda: fake

    resp = client.post(
        "/tools/update-hubspot",
        json={"hubspot_vid": "VID-123", "properties": {"lead_status": "qualified"}},
        headers=API_KEY_HEADER,
    )

    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["vid"] == "VID-123"
    assert fake.calls == [("VID-123", {"lead_status": "qualified"})]


def test_send_sms_calls_service(client, aws_env, seed_lead_data):
    """Override TextusService; assert it's called with exact arguments and returns message_id."""
    from apps.api.main import app
    from apps.api.dependencies import get_textus_service
    from apps.api.services.textus import SendResult

    class FakeTextus:
        def __init__(self):
            self.calls = []

        def send_sms(self, *, lead_id, body):
            self.calls.append({"lead_id": lead_id, "body": body})
            return SendResult(message_id="test-msg-id", textus_message_id="textus-msg-99")

    fake = FakeTextus()
    app.dependency_overrides[get_textus_service] = lambda: fake

    resp = client.post(
        "/tools/send-sms",
        json={"lead_id": "+15551234567", "body": "Hello from the test"},
        headers=API_KEY_HEADER,
    )

    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["message_id"] == "test-msg-id"
    assert body["textus_message_id"] == "textus-msg-99"
    assert fake.calls == [{"lead_id": "+15551234567", "body": "Hello from the test"}]
