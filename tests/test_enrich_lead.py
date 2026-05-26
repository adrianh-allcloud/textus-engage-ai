"""Tests for enrich_lead Lambda handler."""

import json
import os
import pytest

os.environ["LEAD_PROFILES_TABLE"] = "test-lead-profiles"
os.environ["SECRETS_NAME"] = "test/api-keys"
os.environ["POWERTOOLS_SERVICE_NAME"] = "test-enrich-lead"
os.environ["POWERTOOLS_LOG_LEVEL"] = "DEBUG"


def _load_event(filename: str) -> dict:
    path = os.path.join(os.path.dirname(__file__), "events", filename)
    with open(path) as f:
        return json.load(f)


class TestEnrichLead:
    """Test suite for ZoomInfo enrichment Lambda."""

    def test_zoominfo_response_schema(self):
        """Verify ZoomInfo sample response has expected fields."""
        response = _load_event("zoominfo_response.json")
        assert response["status"] == "success"
        company = response["data"]["company"]
        assert "employee_count" in company
        assert "industry" in company
        assert "tech_stack" in company

    def test_enrichment_updates_lead_profile(self):
        """Verify enrichment data is written to LeadProfiles table."""
        # TODO: Implement with mocked DynamoDB
        pass

    def test_zoominfo_failure_sets_failed_status(self):
        """Verify ZoomInfo API failure sets enrichment_status to 'failed'."""
        # TODO: Implement with mocked HTTP client
        pass
