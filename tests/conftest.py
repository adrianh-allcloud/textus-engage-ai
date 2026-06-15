"""
Shared pytest fixtures for Lambda handler tests.

Uses moto to mock DynamoDB + EventBridge so the @idempotent decorator works
normally against a mock persistence table. Each test gets a fresh AWS
environment via the `aws_env` fixture (autouse).

Environment variables are set BEFORE any handler module is imported so that
module-level `boto3.resource()` / `os.environ[...]` calls bind to moto's
mocked clients rather than a real AWS endpoint.
"""

import importlib
import json
import os
import sys
from pathlib import Path

import boto3
import pytest
from moto import mock_aws

# --- Constants used across tests ---
AWS_REGION = "us-east-1"
LEAD_PROFILES_TABLE = "test-lead-profiles"
MESSAGES_TABLE = "test-messages"
SESSIONS_TABLE = "test-sessions"
IDEMPOTENCY_TABLE = "test-idempotency"
EVENT_BUS_NAME = "test-event-bus"
SECRETS_NAME = "test-api-keys"
SCHEDULING_URL_PARAM_NAME = "/test/scheduling-url"
SCHEDULING_URL_VALUE = "https://meetings.example.com/test-handoff"
TEXTUS_API_KEY = "test-textus-token"
TEXTUS_ACCOUNT_SLUG = "pupstar-denver-pup"
DECISION_LOGS_TABLE = "test-decision-logs"

# Path to the lambdas/ directory so tests can import handler modules directly.
LAMBDAS_DIR = Path(__file__).parent.parent / "src" / "apps" / "lambdas"


def _set_aws_env():
    """Set env vars required by handler modules at import time."""
    os.environ["AWS_DEFAULT_REGION"] = AWS_REGION
    os.environ["AWS_ACCESS_KEY_ID"] = "testing"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"
    os.environ["AWS_SESSION_TOKEN"] = "testing"
    os.environ["LEAD_PROFILES_TABLE"] = LEAD_PROFILES_TABLE
    os.environ["MESSAGES_TABLE"] = MESSAGES_TABLE
    os.environ["SESSIONS_TABLE"] = SESSIONS_TABLE
    os.environ["IDEMPOTENCY_TABLE"] = IDEMPOTENCY_TABLE
    os.environ["DECISION_LOGS_TABLE"] = DECISION_LOGS_TABLE
    os.environ["EVENT_BUS_NAME"] = EVENT_BUS_NAME
    os.environ["SECRETS_NAME"] = SECRETS_NAME
    os.environ["SCHEDULING_URL_PARAM_NAME"] = SCHEDULING_URL_PARAM_NAME
    os.environ["POWERTOOLS_SERVICE_NAME"] = "test"
    os.environ["POWERTOOLS_LOG_LEVEL"] = "WARNING"
    os.environ["POWERTOOLS_TRACE_DISABLED"] = "true"


def _create_dynamodb_tables():
    """Create the DynamoDB tables the handlers expect."""
    ddb = boto3.resource("dynamodb", region_name=AWS_REGION)
    ddb.create_table(
        TableName=LEAD_PROFILES_TABLE,
        KeySchema=[{"AttributeName": "lead_id", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "lead_id", "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST",
    )
    ddb.create_table(
        TableName=MESSAGES_TABLE,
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
    ddb.create_table(
        TableName=SESSIONS_TABLE,
        KeySchema=[{"AttributeName": "session_id", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "session_id", "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST",
    )
    ddb.create_table(
        TableName=IDEMPOTENCY_TABLE,
        KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST",
    )
    ddb.create_table(
        TableName=DECISION_LOGS_TABLE,
        KeySchema=[
            {"AttributeName": "lead_id", "KeyType": "HASH"},
            {"AttributeName": "timestamp", "KeyType": "RANGE"},
        ],
        AttributeDefinitions=[
            {"AttributeName": "lead_id", "AttributeType": "S"},
            {"AttributeName": "timestamp", "AttributeType": "S"},
        ],
        BillingMode="PAY_PER_REQUEST",
    )


def _create_event_bus():
    events = boto3.client("events", region_name=AWS_REGION)
    events.create_event_bus(Name=EVENT_BUS_NAME)


def _create_secret():
    """Populate Secrets Manager with the JSON shape the handlers expect."""
    sm = boto3.client("secretsmanager", region_name=AWS_REGION)
    sm.create_secret(
        Name=SECRETS_NAME,
        SecretString=json.dumps(
            {
                "textus_api_key": TEXTUS_API_KEY,
                "textus_account_slug": TEXTUS_ACCOUNT_SLUG,
                "textus_webhook_secret": "test-webhook-secret",
                "hubspot_api_key": "test-hubspot-token",
                "hubspot_webhook_secret": "test-hubspot-webhook-secret",
            }
        ),
    )


def _create_ssm_param():
    """Populate SSM Parameter Store with the scheduling URL."""
    ssm = boto3.client("ssm", region_name=AWS_REGION)
    ssm.put_parameter(
        Name=SCHEDULING_URL_PARAM_NAME,
        Value=SCHEDULING_URL_VALUE,
        Type="String",
    )


def _load_handler(lambda_name: str):
    """
    Load a Lambda handler module from lambdas/<name>/handler.py.

    Forces a fresh import so module-level boto3 resources bind to the
    current moto-mocked clients (not a resource cached from a prior test).
    """
    module_name = f"handler_{lambda_name}"
    sys.modules.pop(module_name, None)

    matches = list(LAMBDAS_DIR.rglob(f"{lambda_name}/handler.py"))
    if len(matches) != 1:
        raise FileNotFoundError(
            f"expected exactly one {lambda_name}/handler.py under {LAMBDAS_DIR}, got {len(matches)}"
        )
    handler_path = matches[0]
    spec = importlib.util.spec_from_file_location(module_name, handler_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def aws_env():
    """
    Spin up a fresh moto AWS environment with all tables and the event bus.

    Yields a dict with `dynamodb`, `events`, and table-handle shortcuts so
    tests can read back what the handler wrote.
    """
    _set_aws_env()
    with mock_aws():
        _create_dynamodb_tables()
        _create_event_bus()
        _create_secret()
        _create_ssm_param()

        # Clear any cached parameters from a prior test so this test sees
        # the freshly mocked Secrets Manager / SSM values.
        from aws_lambda_powertools.utilities import parameters
        parameters.clear_caches()

        ddb = boto3.resource("dynamodb", region_name=AWS_REGION)
        events = boto3.client("events", region_name=AWS_REGION)

        yield {
            "dynamodb": ddb,
            "events": events,
            "lead_profiles": ddb.Table(LEAD_PROFILES_TABLE),
            "messages": ddb.Table(MESSAGES_TABLE),
            "sessions": ddb.Table(SESSIONS_TABLE),
            "idempotency": ddb.Table(IDEMPOTENCY_TABLE),
            "decision_logs": ddb.Table(DECISION_LOGS_TABLE),
        }


@pytest.fixture
def ingest_mql(aws_env):
    """Load ingest_mql.handler with moto-backed AWS clients."""
    return _load_handler("ingest_mql")


@pytest.fixture
def ingest_sms(aws_env):
    """Load ingest_sms.handler with moto-backed AWS clients."""
    return _load_handler("ingest_sms")


@pytest.fixture
def enrich_lead(aws_env):
    """Load enrich_lead.handler with moto-backed AWS clients."""
    return _load_handler("enrich_lead")



@pytest.fixture
def hubspot_mql_event():
    """Load the canonical HubSpot MQL test event from tests/events/."""
    path = Path(__file__).parent / "events" / "hubspot_mql_webhook.json"
    return json.loads(path.read_text())


@pytest.fixture
def textus_sms_event():
    """Load the canonical TextUs inbound SMS test event from tests/events/."""
    path = Path(__file__).parent / "events" / "textus_sms_inbound.json"
    return json.loads(path.read_text())
