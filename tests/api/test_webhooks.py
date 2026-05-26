"""Tests for /webhooks/textus and /webhooks/hubspot."""

import base64
import hashlib
import hmac
import json


def _textus_sig(body: bytes, secret: str) -> str:
    return hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def _hubspot_sig(body: bytes, secret: str) -> str:
    return base64.b64encode(hmac.new(secret.encode(), body, hashlib.sha256).digest()).decode()


def test_textus_webhook_publishes_via_service(client):
    """Happy path — override publisher to capture the call."""
    from apps.api.main import app
    from apps.api.dependencies import get_webhook_publisher

    class FakePublisher:
        def __init__(self):
            self.published = []

        def publish_textus(self, body, sig):
            self.published.append((body, sig))

        def publish_hubspot(self, body, sig):
            raise AssertionError("wrong method called")

    fake = FakePublisher()
    app.dependency_overrides[get_webhook_publisher] = lambda: fake

    body = json.dumps({"event": "test"}).encode()
    sig = _textus_sig(body, "textus_secret_value")
    resp = client.post(
        "/webhooks/textus",
        content=body,
        headers={"X-TextUs-Signature": sig, "Content-Type": "application/json"},
    )
    assert resp.status_code == 200
    assert len(fake.published) == 1
    assert fake.published[0][1] == sig


def test_textus_webhook_rejects_bad_signature(client):
    """Bad signature — use the real WebhookPublisher so HMAC math is exercised."""
    resp = client.post(
        "/webhooks/textus",
        content=b'{"x":1}',
        headers={"X-TextUs-Signature": "deadbeef", "Content-Type": "application/json"},
    )
    assert resp.status_code == 401


def test_hubspot_webhook_publishes_via_service(client):
    """Happy path — override publisher to capture the call."""
    from apps.api.main import app
    from apps.api.dependencies import get_webhook_publisher

    class FakePublisher:
        def __init__(self):
            self.published = []

        def publish_textus(self, body, sig):
            raise AssertionError("wrong method called")

        def publish_hubspot(self, body, sig):
            self.published.append((body, sig))

    fake = FakePublisher()
    app.dependency_overrides[get_webhook_publisher] = lambda: fake

    body = json.dumps({"event": "test"}).encode()
    sig = _hubspot_sig(body, "hubspot_secret_value")
    resp = client.post(
        "/webhooks/hubspot",
        content=body,
        headers={"X-HubSpot-Signature-v3": sig, "Content-Type": "application/json"},
    )
    assert resp.status_code == 200
    assert len(fake.published) == 1
    assert fake.published[0][1] == sig


def test_hubspot_webhook_rejects_bad_signature(client):
    """Bad signature — use the real WebhookPublisher so HMAC math is exercised."""
    resp = client.post(
        "/webhooks/hubspot",
        content=b'{"x":1}',
        headers={"X-HubSpot-Signature-v3": "AAAA", "Content-Type": "application/json"},
    )
    assert resp.status_code == 401
