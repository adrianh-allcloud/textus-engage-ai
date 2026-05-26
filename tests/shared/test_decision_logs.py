import os

os.environ.setdefault("DECISION_LOGS_TABLE", "test-decision-logs")
os.environ.setdefault("AWS_REGION", "us-east-1")

from lib.schemas.decision_logs import DecisionLog


def test_decision_log_instantiates():
    log = DecisionLog(
        lead_id="+15551234567",
        timestamp="2026-05-12T10:00:00Z",
        actor="agent",
        decision="qualify",
        rationale="3 follow-ups answered positively",
    )
    assert log.actor == "agent"
    assert log.decision == "qualify"


def test_decision_log_optional_fields_default_none():
    log = DecisionLog(
        lead_id="+15551234567",
        timestamp="2026-05-12T10:00:00Z",
        actor="system",
        decision="handoff",
    )
    assert log.rationale is None
    assert log.metadata is None


def test_decision_log_table_name_from_env():
    assert DecisionLog.Meta.table_name == "test-decision-logs"
