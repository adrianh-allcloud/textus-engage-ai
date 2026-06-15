"""Tests for ingest_sms Lambda handler."""

import json
import time

import pytest


class _Ctx:
    function_name = "ingest_sms"
    function_version = "$LATEST"
    invoked_function_arn = (
        "arn:aws:lambda:us-east-1:123456789012:function:ingest_sms"
    )
    memory_limit_in_mb = 256
    aws_request_id = "test-request-id"
    log_group_name = "/aws/lambda/ingest_sms"
    log_stream_name = "test-stream"

    def get_remaining_time_in_millis(self):
        return 30000


# -- Happy path ---------------------------------------------------------------


class TestHappyPath:
    """Valid TextUs payload produces a Messages record, a Session, and an event."""

    def test_phone_becomes_lead_id(self, ingest_sms, aws_env, textus_sms_event):
        response = ingest_sms.handler(textus_sms_event, _Ctx())

        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert body["lead_id"] == "+13035551234"

    def test_message_record_written(self, ingest_sms, aws_env, textus_sms_event):
        ingest_sms.handler(textus_sms_event, _Ctx())

        items = aws_env["messages"].query(
            KeyConditionExpression="lead_id = :lid",
            ExpressionAttributeValues={":lid": "+13035551234"},
        )["Items"]

        assert len(items) == 1
        record = items[0]
        assert record["lead_id"] == "+13035551234"
        # message_id is an opaque UUID4, distinct from textus_message_id.
        assert isinstance(record["message_id"], str) and len(record["message_id"]) == 36
        assert record["textus_message_id"] == "/messages/6Nvq9L"
        # phone dropped — equals lead_id per ADR-001.
        assert "phone" not in record
        assert record["body"].startswith("Hi, I saw your demo page")
        assert record["conversation_slug"] == "JYnJBY"
        assert record["contact_name"] == "Jane Doe"
        assert record["contact_id"] == "/contacts/Vled2N"
        assert record["action"] == "message.received"
        assert record["status"] == "received"
        # timestamp normalized to canonical +0000 form.
        assert record["timestamp"].endswith("+0000")

    def test_in_direction_normalized_to_inbound(
        self, ingest_sms, aws_env, textus_sms_event
    ):
        """Real TextUs sends 'in'; we normalize to 'inbound' for downstream consumers."""
        ingest_sms.handler(textus_sms_event, _Ctx())

        items = aws_env["messages"].query(
            KeyConditionExpression="lead_id = :lid",
            ExpressionAttributeValues={":lid": "+13035551234"},
        )["Items"]
        assert items[0]["direction"] == "inbound"

    def test_out_direction_reconciles_existing_row(
        self, ingest_sms, aws_env, textus_sms_event
    ):
        """Delivery callbacks (direction='out') reconcile the existing outbound row via GSI, updating status."""
        aws_env["messages"].put_item(Item={
            "lead_id": "+13035551234",
            "message_id": "00000000-0000-0000-0000-000000000099",
            "timestamp": "2026-04-15T14:30:00.000000+0000",
            "direction": "outbound",
            "status": "queued",
            "body": "previously sent",
            "textus_message_id": "/messages/outbound-1",
        })

        textus_sms_event["detail"]["message"]["direction"] = "out"
        textus_sms_event["detail"]["action"] = "message.delivered"
        textus_sms_event["detail"]["message"]["id"] = "/messages/outbound-1"
        textus_sms_event["detail"]["message"]["status"] = "delivered"
        ingest_sms.handler(textus_sms_event, _Ctx())

        items = aws_env["messages"].query(
            KeyConditionExpression="lead_id = :lid",
            ExpressionAttributeValues={":lid": "+13035551234"},
        )["Items"]
        assert len(items) == 1  # updated in place, not duplicated
        assert items[0]["direction"] == "outbound"
        assert items[0]["status"] == "delivered"

    def test_legacy_incoming_direction_still_normalized(
        self, ingest_sms, aws_env, textus_sms_event
    ):
        """The docs-documented long form 'incoming' still maps to 'inbound' (backwards compat)."""
        textus_sms_event["detail"]["message"]["direction"] = "incoming"
        ingest_sms.handler(textus_sms_event, _Ctx())

        items = aws_env["messages"].query(
            KeyConditionExpression="lead_id = :lid",
            ExpressionAttributeValues={":lid": "+13035551234"},
        )["Items"]
        assert items[0]["direction"] == "inbound"

    def test_raw_payload_preserved(self, ingest_sms, aws_env, textus_sms_event):
        ingest_sms.handler(textus_sms_event, _Ctx())

        items = aws_env["messages"].query(
            KeyConditionExpression="lead_id = :lid",
            ExpressionAttributeValues={":lid": "+13035551234"},
        )["Items"]

        raw = json.loads(items[0]["raw_payload"])
        assert raw["conversation"]["phoneNumber"] == "+13035551234"
        assert raw["message"]["id"] == "/messages/6Nvq9L"

    def test_session_upserted(self, ingest_sms, aws_env, textus_sms_event):
        """Session row keyed by conversation slug, with active status and TTL."""
        ingest_sms.handler(textus_sms_event, _Ctx())

        session = aws_env["sessions"].get_item(Key={"session_id": "JYnJBY"})["Item"]
        assert session["lead_id"] == "+13035551234"
        assert session["status"] == "active"
        assert "last_activity" in session

        ttl = int(session["ttl"])
        now = int(time.time())
        # TTL ~24h out.
        assert ttl > now + (23 * 3600)
        assert ttl < now + (25 * 3600)


# -- Error handling -----------------------------------------------------------


class TestErrorHandling:
    """Missing phone in the conversation envelope should fail loud."""

    def test_missing_conversation_phone_raises(
        self, ingest_sms, aws_env, textus_sms_event
    ):
        del textus_sms_event["detail"]["conversation"]["phoneNumber"]

        with pytest.raises(ValueError, match="Missing conversation.phoneNumber"):
            ingest_sms.handler(textus_sms_event, _Ctx())

    def test_empty_phone_raises(self, ingest_sms, aws_env, textus_sms_event):
        textus_sms_event["detail"]["conversation"]["phoneNumber"] = ""

        with pytest.raises(ValueError, match="Missing conversation.phoneNumber"):
            ingest_sms.handler(textus_sms_event, _Ctx())


# -- Session preservation -----------------------------------------------------


class TestSessionPreservation:
    """Inbound SMS upsert (update_item) must not clobber agent-added session fields."""

    def test_agent_added_fields_survive_sms_upsert(
        self, ingest_sms, aws_env, textus_sms_event
    ):
        aws_env["sessions"].put_item(
            Item={
                "session_id": "JYnJBY",
                "agent_summary": "Prospect asked about pricing",
                "qualification_score": 7,
            }
        )

        ingest_sms.handler(textus_sms_event, _Ctx())

        session = aws_env["sessions"].get_item(Key={"session_id": "JYnJBY"})["Item"]
        assert session["lead_id"] == "+13035551234"
        assert session["status"] == "active"
        assert session["agent_summary"] == "Prospect asked about pricing"
        assert int(session["qualification_score"]) == 7


# -- Idempotency --------------------------------------------------------------


class TestIdempotency:
    """Same TextUs message.id → exactly one Messages row, even on replay."""

    def test_duplicate_message_id_writes_once(
        self, ingest_sms, aws_env, textus_sms_event
    ):
        ingest_sms.handler(textus_sms_event, _Ctx())

        # Tampered body would appear if the handler body re-ran.
        textus_sms_event["detail"]["message"]["body"] = "SHOULD-NOT-APPEAR"

        ingest_sms.handler(textus_sms_event, _Ctx())

        items = aws_env["messages"].query(
            KeyConditionExpression="lead_id = :lid",
            ExpressionAttributeValues={":lid": "+13035551234"},
        )["Items"]

        assert len(items) == 1
        assert items[0]["body"].startswith("Hi, I saw your demo page")

    def test_different_message_ids_both_write(
        self, ingest_sms, aws_env, textus_sms_event
    ):
        ingest_sms.handler(textus_sms_event, _Ctx())

        textus_sms_event["detail"]["message"]["id"] = "/messages/DIFFERENT"
        textus_sms_event["detail"]["message"]["body"] = "Second message"
        textus_sms_event["detail"]["message"]["displayTimestamp"] = (
            "2026-04-15T14:31:00.000Z"
        )

        ingest_sms.handler(textus_sms_event, _Ctx())

        items = aws_env["messages"].query(
            KeyConditionExpression="lead_id = :lid",
            ExpressionAttributeValues={":lid": "+13035551234"},
        )["Items"]

        assert len(items) == 2


# -- EventBridge publishing ---------------------------------------------------


class TestEventPublishing:
    """sms.received is published on success; failure surfaces as RuntimeError."""

    def test_runtime_error_when_put_events_fails(
        self, ingest_sms, aws_env, textus_sms_event, monkeypatch
    ):
        import lib.events

        def fake_put_events(**kwargs):
            return {
                "FailedEntryCount": 1,
                "Entries": [{"ErrorCode": "InternalException", "ErrorMessage": "test"}],
            }

        monkeypatch.setattr(lib.events._default_client, "put_events", fake_put_events)

        with pytest.raises(RuntimeError):
            ingest_sms.handler(textus_sms_event, _Ctx())
