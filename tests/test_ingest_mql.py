"""
Tests for ingest_mql Lambda handler.

Exercises the phone-as-canonical lead_id behavior (ADR-001 Decision 1),
UTM parsing coverage, DynamoDB writes, and EventBridge publishing.

Idempotency dedup is verified via replay against a moto-backed
Powertools persistence table — a second invocation with the same
HubSpot vid must NOT write a second LeadProfiles record.
"""

import json

import pytest


# -- Lambda context stub ------------------------------------------------------


class _Ctx:
    """Minimal Lambda context for @idempotent + Powertools tracer decorators."""
    function_name = "ingest_mql"
    function_version = "$LATEST"
    invoked_function_arn = (
        "arn:aws:lambda:us-east-1:123456789012:function:ingest_mql"
    )
    memory_limit_in_mb = 256
    aws_request_id = "test-request-id"
    log_group_name = "/aws/lambda/ingest_mql"
    log_stream_name = "test-stream"

    def get_remaining_time_in_millis(self):
        return 30000


# -- Happy path ---------------------------------------------------------------


class TestHappyPath:
    """Valid MQL payload produces a LeadProfiles record and a published event."""

    def test_phone_becomes_lead_id(self, ingest_mql, aws_env, hubspot_mql_event):
        response = ingest_mql.handler(hubspot_mql_event, _Ctx())

        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert body["lead_id"] == "+13035551234"

    def test_lead_record_written_to_dynamodb(self, ingest_mql, aws_env, hubspot_mql_event):
        ingest_mql.handler(hubspot_mql_event, _Ctx())

        item = aws_env["lead_profiles"].get_item(
            Key={"lead_id": "+13035551234"}
        )["Item"]

        assert item["lead_id"] == "+13035551234"
        assert item["phone"] == "+13035551234"
        assert item["status"] == "MQL"
        assert item["source"] == "hubspot"
        assert item["email"] == "jane.doe@acmecorp.com"
        assert item["first_name"] == "Jane"
        assert item["last_name"] == "Doe"
        assert item["company"] == "Acme Corp"
        assert item["enrichment_status"] == "pending"

    def test_hubspot_vid_stored_as_separate_field(
        self, ingest_mql, aws_env, hubspot_mql_event
    ):
        """Canonical lead_id is phone; vid is kept as hubspot_vid for cross-ref."""
        ingest_mql.handler(hubspot_mql_event, _Ctx())

        item = aws_env["lead_profiles"].get_item(
            Key={"lead_id": "+13035551234"}
        )["Item"]

        assert item["hubspot_vid"] == "12345"
        # The vid must NOT be the lead_id
        assert item["lead_id"] != "12345"

    def test_all_five_utms_captured(self, ingest_mql, aws_env, hubspot_mql_event):
        """All five standard HubSpot UTM fields should land on the record."""
        ingest_mql.handler(hubspot_mql_event, _Ctx())

        item = aws_env["lead_profiles"].get_item(
            Key={"lead_id": "+13035551234"}
        )["Item"]

        assert item["utm_source"] == "google"
        assert item["utm_medium"] == "cpc"
        assert item["utm_campaign"] == "q2-sms-platform"
        assert item["utm_content"] == "cta_banner_top"
        assert item["utm_term"] == "sms for sales team"

    def test_lead_source_from_hs_analytics_source(
        self, ingest_mql, aws_env, hubspot_mql_event
    ):
        ingest_mql.handler(hubspot_mql_event, _Ctx())
        item = aws_env["lead_profiles"].get_item(
            Key={"lead_id": "+13035551234"}
        )["Item"]
        assert item["lead_source"] == "PAID_SEARCH"

    def test_raw_payload_preserved(self, ingest_mql, aws_env, hubspot_mql_event):
        """The original HubSpot detail payload should be stored as JSON."""
        ingest_mql.handler(hubspot_mql_event, _Ctx())

        item = aws_env["lead_profiles"].get_item(
            Key={"lead_id": "+13035551234"}
        )["Item"]

        raw = json.loads(item["raw_hubspot_payload"])
        assert raw["vid"] == 12345
        assert raw["properties"]["phone"]["value"] == "+13035551234"


# -- Error handling -----------------------------------------------------------


class TestErrorHandling:
    """Missing / malformed payloads should surface as clear exceptions."""

    def test_missing_phone_raises_value_error(
        self, ingest_mql, aws_env, hubspot_mql_event
    ):
        """Phone is required — the canonical lead_id can't be assigned without it."""
        del hubspot_mql_event["detail"]["properties"]["phone"]

        with pytest.raises(ValueError, match="Missing phone"):
            ingest_mql.handler(hubspot_mql_event, _Ctx())

    def test_empty_phone_string_raises_value_error(
        self, ingest_mql, aws_env, hubspot_mql_event
    ):
        hubspot_mql_event["detail"]["properties"]["phone"]["value"] = ""

        with pytest.raises(ValueError, match="Missing phone"):
            ingest_mql.handler(hubspot_mql_event, _Ctx())

    def test_missing_vid_still_succeeds_with_empty_hubspot_vid(
        self, ingest_mql, aws_env, hubspot_mql_event
    ):
        """
        If HubSpot ever drops vid/objectId/id from the payload, we still want
        the lead captured (phone is what matters). hubspot_vid stores '' in
        that case.
        """
        del hubspot_mql_event["detail"]["vid"]
        del hubspot_mql_event["detail"]["objectId"]

        response = ingest_mql.handler(hubspot_mql_event, _Ctx())

        assert response["statusCode"] == 200
        item = aws_env["lead_profiles"].get_item(
            Key={"lead_id": "+13035551234"}
        )["Item"]
        assert item["hubspot_vid"] == ""


# -- vid fallback chain -------------------------------------------------------


class TestHubspotVidFallback:
    """vid > objectId > id — matches the idempotency jmespath order."""

    def test_objectid_used_when_vid_missing(
        self, ingest_mql, aws_env, hubspot_mql_event
    ):
        del hubspot_mql_event["detail"]["vid"]
        # objectId is still 12345 in the fixture
        ingest_mql.handler(hubspot_mql_event, _Ctx())

        item = aws_env["lead_profiles"].get_item(
            Key={"lead_id": "+13035551234"}
        )["Item"]
        assert item["hubspot_vid"] == "12345"

    def test_id_used_when_vid_and_objectid_missing(
        self, ingest_mql, aws_env, hubspot_mql_event
    ):
        del hubspot_mql_event["detail"]["vid"]
        del hubspot_mql_event["detail"]["objectId"]
        hubspot_mql_event["detail"]["id"] = "fallback-id-99"

        ingest_mql.handler(hubspot_mql_event, _Ctx())

        item = aws_env["lead_profiles"].get_item(
            Key={"lead_id": "+13035551234"}
        )["Item"]
        assert item["hubspot_vid"] == "fallback-id-99"


# -- Idempotency --------------------------------------------------------------


class TestIdempotency:
    """
    Same HubSpot vid → exactly one DynamoDB write, regardless of how many
    times EventBridge retries.
    """

    def test_duplicate_vid_only_writes_once(
        self, ingest_mql, aws_env, hubspot_mql_event
    ):
        # First invocation
        ingest_mql.handler(hubspot_mql_event, _Ctx())

        # Tamper with the raw payload so we can detect whether the handler
        # body ran again (if it did, the record would be rewritten with the
        # new raw_hubspot_payload content).
        hubspot_mql_event["detail"]["properties"]["company"]["value"] = "SHOULD-NOT-APPEAR"

        # Second invocation with same vid — should be short-circuited
        ingest_mql.handler(hubspot_mql_event, _Ctx())

        item = aws_env["lead_profiles"].get_item(
            Key={"lead_id": "+13035551234"}
        )["Item"]
        # Handler body did not re-run; company name is the original
        assert item["company"] == "Acme Corp"

    def test_different_vids_both_write(
        self, ingest_mql, aws_env, hubspot_mql_event
    ):
        """Two different vids → two lead records. Idempotency is keyed on vid only."""
        # First lead
        ingest_mql.handler(hubspot_mql_event, _Ctx())

        # Second lead — different vid and different phone
        hubspot_mql_event["detail"]["vid"] = 67890
        hubspot_mql_event["detail"]["objectId"] = 67890
        hubspot_mql_event["detail"]["properties"]["phone"]["value"] = "+14155550000"
        ingest_mql.handler(hubspot_mql_event, _Ctx())

        assert aws_env["lead_profiles"].get_item(
            Key={"lead_id": "+13035551234"}
        ).get("Item") is not None
        assert aws_env["lead_profiles"].get_item(
            Key={"lead_id": "+14155550000"}
        ).get("Item") is not None


# -- EventBridge publishing ---------------------------------------------------


class TestEventPublishing:
    """lead.created is published on success; failure surfaces as RuntimeError."""

    def test_runtime_error_when_put_events_fails(
        self, ingest_mql, aws_env, hubspot_mql_event, monkeypatch
    ):
        """
        Simulate EventBridge rejecting the entry by monkeypatching the client
        to return a non-zero FailedEntryCount. The handler must raise.
        """
        import lib.events

        def fake_put_events(**kwargs):
            return {
                "FailedEntryCount": 1,
                "Entries": [{"ErrorCode": "InternalException", "ErrorMessage": "test"}],
            }

        monkeypatch.setattr(lib.events._default_client, "put_events", fake_put_events)

        with pytest.raises(RuntimeError):
            ingest_mql.handler(hubspot_mql_event, _Ctx())
