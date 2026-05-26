import os

os.environ.setdefault("LEAD_PROFILES_TABLE", "test-lead-profiles")
os.environ.setdefault("AWS_REGION", "us-east-1")

from lib.schemas.leads import Lead


def test_lead_instantiates_with_required_fields():
    from datetime import datetime, timezone
    lead = Lead(
        lead_id="+15551234567",
        status="MQL",
        updated_at=datetime.now(timezone.utc),
    )
    assert lead.lead_id == "+15551234567"
    assert lead.status == "MQL"


def test_lead_optional_fields_default_none():
    from datetime import datetime, timezone
    lead = Lead(
        lead_id="+15551234567",
        status="MQL",
        updated_at=datetime.now(timezone.utc),
    )
    assert lead.hubspot_vid is None
    assert lead.email is None


def test_lead_table_name_from_env():
    assert Lead.Meta.table_name == "test-lead-profiles"


def test_lead_has_status_index_gsi():
    assert hasattr(Lead, "status_index")
