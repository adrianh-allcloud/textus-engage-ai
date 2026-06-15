"""Tests for the CRM (HubSpot) route at /crm/update-hubspot."""

API_KEY_HEADER = {"X-API-Key": "test_agent_key_123"}


def test_crm_route_rejects_missing_api_key(client):
    resp = client.post(
        "/crm/update-hubspot",
        json={"hubspot_vid": "VID-123", "properties": {}},
    )
    assert resp.status_code in (401, 422)


def test_crm_route_rejects_wrong_api_key(client):
    resp = client.post(
        "/crm/update-hubspot",
        json={"hubspot_vid": "VID-123", "properties": {}},
        headers={"X-API-Key": "wrong"},
    )
    assert resp.status_code == 401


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
        "/crm/update-hubspot",
        json={"hubspot_vid": "VID-123", "properties": {"lead_status": "qualified"}},
        headers=API_KEY_HEADER,
    )

    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["vid"] == "VID-123"
    assert fake.calls == [("VID-123", {"lead_status": "qualified"})]


def test_no_tools_collection(client, aws_env):
    """The /tools/* collection is gone (404)."""
    assert client.get("/tools/lead-context", params={"lead_id": "+15551234567"},
                      headers=API_KEY_HEADER).status_code == 404
    assert client.post("/tools/send-sms", json={"lead_id": "+1", "body": "x"},
                       headers=API_KEY_HEADER).status_code == 404
    assert client.post("/tools/update-hubspot", json={"hubspot_vid": "V", "properties": {}},
                       headers=API_KEY_HEADER).status_code == 404
