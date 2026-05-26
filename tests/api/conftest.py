"""Test fixtures for the FastAPI service."""

import json
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from moto import mock_aws
import boto3

# Make src/ importable
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

os.environ["SECRETS_NAME"] = "test-api-keys"
os.environ["EVENT_BUS_NAME"] = "test-bus"
os.environ["AWS_REGION"] = "us-east-1"
os.environ["AWS_DEFAULT_REGION"] = "us-east-1"
os.environ["AWS_ACCESS_KEY_ID"] = "testing"
os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"
os.environ["AWS_SESSION_TOKEN"] = "testing"
os.environ["LEAD_PROFILES_TABLE"] = "test-lead-profiles"
os.environ["MESSAGES_TABLE"] = "test-messages"
os.environ["POWERTOOLS_SERVICE_NAME"] = "test"
os.environ["POWERTOOLS_LOG_LEVEL"] = "WARNING"
os.environ["POWERTOOLS_TRACE_DISABLED"] = "true"

_SECRET_VALUE = {
    "textus_webhook_secret": "textus_secret_value",
    "hubspot_webhook_secret": "hubspot_secret_value",
    "agent_api_key": "test_agent_key_123",
    "textus_api_key": "test_textus_api_key",
    "textus_account_slug": "test-slug",
    "hubspot_api_key": "test_hubspot_api_key",
}


@pytest.fixture
def aws_env():
    """Moto-backed AWS env with the api_keys secret seeded."""
    with mock_aws():
        sm = boto3.client("secretsmanager", region_name="us-east-1")
        sm.create_secret(
            Name="test-api-keys",
            SecretString=json.dumps(_SECRET_VALUE),
        )
        events = boto3.client("events", region_name="us-east-1")
        events.create_event_bus(Name="test-bus")

        # Clear the Powertools parameters cache so each test sees the seeded value.
        # Also force-reset the Powertools SecretsProvider so it creates a new
        # boto3 client bound to the moto mock (not a real-AWS client from a
        # previous test run).
        from aws_lambda_powertools.utilities import parameters
        try:
            parameters.clear_caches()
        except Exception:
            pass
        # Reset cached provider so it picks up the mocked boto3 client.
        try:
            from aws_lambda_powertools.utilities.parameters import secrets as _secrets_mod
            _secrets_mod._DEFAULT_PROVIDERS.clear()
        except Exception:
            pass

        # Reset the lib.events module-level default client so it uses moto.
        import lib.events as _events_mod
        import importlib
        # Rebuild the default client inside the mock context.
        _events_mod._default_client = boto3.client("events", region_name="us-east-1")

        # Create DynamoDB tables for tool endpoint tests.
        ddb = boto3.resource("dynamodb", region_name="us-east-1")
        ddb.create_table(
            TableName="test-lead-profiles",
            KeySchema=[{"AttributeName": "lead_id", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "lead_id", "AttributeType": "S"}],
            BillingMode="PAY_PER_REQUEST",
        )
        ddb.create_table(
            TableName="test-messages",
            KeySchema=[
                {"AttributeName": "lead_id", "KeyType": "HASH"},
                {"AttributeName": "message_id", "KeyType": "RANGE"},
            ],
            AttributeDefinitions=[
                {"AttributeName": "lead_id", "AttributeType": "S"},
                {"AttributeName": "message_id", "AttributeType": "S"},
                {"AttributeName": "timestamp", "AttributeType": "S"},
                {"AttributeName": "status", "AttributeType": "S"},
                {"AttributeName": "textus_message_id", "AttributeType": "S"},
            ],
            GlobalSecondaryIndexes=[
                {
                    "IndexName": "lead-timestamp-index",
                    "KeySchema": [
                        {"AttributeName": "lead_id", "KeyType": "HASH"},
                        {"AttributeName": "timestamp", "KeyType": "RANGE"},
                    ],
                    "Projection": {"ProjectionType": "ALL"},
                },
                {
                    "IndexName": "scheduled-send-index",
                    "KeySchema": [
                        {"AttributeName": "status", "KeyType": "HASH"},
                        {"AttributeName": "timestamp", "KeyType": "RANGE"},
                    ],
                    "Projection": {"ProjectionType": "KEYS_ONLY"},
                },
                {
                    "IndexName": "textus-message-id-index",
                    "KeySchema": [
                        {"AttributeName": "textus_message_id", "KeyType": "HASH"},
                    ],
                    "Projection": {"ProjectionType": "KEYS_ONLY"},
                },
            ],
            BillingMode="PAY_PER_REQUEST",
        )

        yield {
            "secrets_client": sm,
            "events_client": events,
            "dynamodb": ddb,
            "lead_profiles": ddb.Table("test-lead-profiles"),
            "messages": ddb.Table("test-messages"),
        }


@pytest.fixture
def client(aws_env):
    # Patch lib.secrets to return the test secret directly, bypassing
    # Powertools' caching layer which may hold a real-AWS boto3 client.
    import lib.secrets as _secrets_mod
    import unittest.mock as mock

    with mock.patch.object(
        _secrets_mod, "get_secret_json", return_value=_SECRET_VALUE
    ):
        from apps.api.main import app
        yield TestClient(app)


@pytest.fixture(autouse=True)
def _clear_dependency_overrides():
    """Ensure no test leaks an override or cached secret into the next test."""
    yield
    from apps.api.main import app
    from apps.api.settings import get_secrets
    app.dependency_overrides.clear()
    get_secrets.cache_clear()  # lru_cache holds the validated Secrets forever otherwise


@pytest.fixture
def seed_lead_data(aws_env):
    """Seed a Lead and a few Messages for tool endpoint tests."""
    # Seed lead profile via boto3 directly
    aws_env["lead_profiles"].put_item(Item={
        "lead_id": "+15551234567",
        "first_name": "Test",
        "last_name": "Lead",
        "email": "test@example.com",
        "status": "MQL",
        "updated_at": "2026-01-01T00:00:00.000000+0000",
    })

    # Seed a couple of messages
    aws_env["messages"].put_item(Item={
        "lead_id": "+15551234567",
        "message_id": "msg-001",
        "timestamp": "2026-01-01T10:00:00.000000+0000",
        "direction": "inbound",
        "status": "received",
        "body": "Hello, I'm interested",
    })
    aws_env["messages"].put_item(Item={
        "lead_id": "+15551234567",
        "message_id": "msg-002",
        "timestamp": "2026-01-01T10:01:00.000000+0000",
        "direction": "outbound",
        "status": "sent",
        "body": "Thanks for reaching out!",
    })
