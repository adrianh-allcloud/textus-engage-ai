import os

os.environ.setdefault("SESSIONS_TABLE", "test-sessions")
os.environ.setdefault("AWS_REGION", "us-east-1")

from datetime import datetime, timezone

from lib.schemas.sessions import Session


def test_session_instantiates():
    sess = Session(
        session_id="sess-abc",
        lead_id="+15551234567",
        status="active",
        started_at=datetime(2026, 5, 12, 10, tzinfo=timezone.utc),
        ttl=1747044000,
    )
    assert sess.session_id == "sess-abc"
    assert sess.lead_id == "+15551234567"


def test_session_has_lead_index_gsi():
    assert hasattr(Session, "lead_index")


def test_session_table_name_from_env():
    assert Session.Meta.table_name == "test-sessions"
