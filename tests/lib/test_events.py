"""Tests for lib.events — EventBridge put_events wrapper."""

from unittest.mock import MagicMock

import pytest


def test_publish_event_calls_put_events_with_expected_shape():
    from lib.events import publish_event

    client = MagicMock()
    client.put_events.return_value = {"FailedEntryCount": 0, "Entries": [{"EventId": "abc"}]}

    publish_event(
        source="textus.ingest",
        detail_type="sms.received",
        detail={"lead_id": "+15551234567"},
        bus_name="test-bus",
        client=client,
    )

    client.put_events.assert_called_once()
    (kwargs,) = client.put_events.call_args_list
    entries = kwargs.kwargs["Entries"]
    assert len(entries) == 1
    assert entries[0]["Source"] == "textus.ingest"
    assert entries[0]["DetailType"] == "sms.received"
    assert entries[0]["EventBusName"] == "test-bus"
    # Detail is JSON-encoded
    import json
    assert json.loads(entries[0]["Detail"]) == {"lead_id": "+15551234567"}


def test_publish_event_raises_on_failed_entries():
    from lib.events import publish_event, EventBridgePublishError

    client = MagicMock()
    client.put_events.return_value = {
        "FailedEntryCount": 1,
        "Entries": [{"ErrorCode": "InternalException", "ErrorMessage": "boom"}],
    }

    with pytest.raises(EventBridgePublishError):
        publish_event(
            source="x",
            detail_type="y",
            detail={},
            bus_name="b",
            client=client,
        )


def test_publish_event_uses_default_client_when_none_given():
    """Smoke test: with no client= kwarg, the function builds its own
    via boto3.client('events'). We patch the import to avoid real AWS."""
    import lib.events

    fake_client = MagicMock()
    fake_client.put_events.return_value = {"FailedEntryCount": 0, "Entries": []}

    # Replace the module-scope default client for this test.
    saved = lib.events._default_client
    lib.events._default_client = fake_client
    try:
        lib.events.publish_event(source="x", detail_type="y", detail={}, bus_name="b")
        fake_client.put_events.assert_called_once()
    finally:
        lib.events._default_client = saved
