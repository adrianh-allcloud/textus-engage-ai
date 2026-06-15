"""Tests for enrich_lead Lambda handler."""

import json
import os

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

os.environ["LEAD_PROFILES_TABLE"] = "test-lead-profiles"
os.environ["SECRETS_NAME"] = "test/api-keys"
os.environ["POWERTOOLS_SERVICE_NAME"] = "test-enrich-lead"
os.environ["POWERTOOLS_LOG_LEVEL"] = "DEBUG"


def _load_event(filename: str) -> dict:
    path = os.path.join(os.path.dirname(__file__), "events", filename)
    with open(path) as f:
        return json.load(f)


@pytest.fixture(scope="module")
def rsa_keypair():
    """A throwaway RSA keypair (PEM strings) standing in for ZoomInfo PKI creds."""
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private_pem = key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode()
    public_pem = (
        key.public_key()
        .public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
        .decode()
    )
    return private_pem, public_pem


class _FakeResp:
    """Minimal urllib3-style response stub."""

    def __init__(self, status: int, payload):
        self.status = status
        self.data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()


class TestZoomInfoPkiAuth:
    """ZoomInfo uses PKI auth: self-sign an RS256 client JWT, exchange for an access token."""

    def test_build_client_jwt_signs_claims_with_private_key(self, enrich_lead, rsa_keypair):
        private_pem, public_pem = rsa_keypair

        token = enrich_lead._build_client_jwt(
            username="user@example.com", client_id="abc123", private_key=private_pem
        )

        claims = jwt.decode(
            token, public_pem, algorithms=["RS256"], audience="enterprise_api"
        )
        assert claims["username"] == "user@example.com"
        assert claims["client_id"] == "abc123"
        assert claims["iss"] == "api-client@zoominfo.com"
        assert claims["aud"] == "enterprise_api"
        assert claims["exp"] > claims["iat"]

    def test_get_jwt_token_authenticates_via_pki_bearer(
        self, enrich_lead, rsa_keypair, monkeypatch
    ):
        private_pem, _ = rsa_keypair
        enrich_lead._jwt_cache.update({"token": None, "expires_at": 0})

        captured = {}

        def fake_request(method, url, **kwargs):
            captured["url"] = url
            captured["headers"] = kwargs.get("headers", {})
            captured["body"] = kwargs.get("body")
            return _FakeResp(200, {"jwt": "access-token-xyz"})

        monkeypatch.setattr(enrich_lead.http, "request", fake_request)

        token = enrich_lead._get_jwt_token(
            username="user@example.com", client_id="abc123", private_key=private_pem
        )

        assert token == "access-token-xyz"
        assert captured["url"].endswith("/authenticate")
        # The access token is obtained by presenting the self-signed client JWT
        # as a bearer — NOT by posting username/password in the body.
        auth = captured["headers"].get("Authorization", "")
        assert auth.startswith("Bearer ")
        assert not captured["body"]
        assert auth.split(" ", 1)[1].count(".") == 2  # header.payload.signature

    def test_get_jwt_token_surfaces_response_body_on_error(
        self, enrich_lead, rsa_keypair, monkeypatch
    ):
        private_pem, _ = rsa_keypair
        enrich_lead._jwt_cache.update({"token": None, "expires_at": 0})

        monkeypatch.setattr(
            enrich_lead.http,
            "request",
            lambda *a, **k: _FakeResp(400, b'{"error":"invalid client_id"}'),
        )

        with pytest.raises(ValueError) as exc:
            enrich_lead._get_jwt_token(
                username="u", client_id="bad", private_key=private_pem
            )

        msg = str(exc.value)
        assert "400" in msg
        assert "invalid client_id" in msg  # body surfaced, not discarded


# Real ZoomInfo enrich response shapes (captured from the live API).
# The matched record is nested at data.result[0].data[0]; the company is
# nested inside that record as {"company": {"id": ..., "name": ...}}.
_CONTACT_RESPONSE = {
    "success": True,
    "data": {
        "outputFields": [["firstName", "companyId"]],
        "result": [
            {
                "input": {"emailaddress": "jane@acme.com"},
                "data": [
                    {
                        "firstName": "Jane",
                        "lastName": "Doe",
                        "jobTitle": "VP Sales",
                        "company": {"id": 405977961, "name": "Acme"},
                    }
                ],
                "matchStatus": "FULL_MATCH",
            }
        ],
    },
}

_COMPANY_RESPONSE = {
    "success": True,
    "data": {
        "result": [
            {
                "input": {"companyid": 405977961},
                "data": [{"id": 405977961, "name": "Acme", "employeeCount": 625}],
                "matchStatus": "FULL_MATCH",
            }
        ]
    },
}


class TestZoomInfoOutputFields:
    """This account's ZoomInfo tier disallows certain output fields; requesting
    them makes the whole enrich call 400. They must not be requested."""

    def test_contact_fields_exclude_disallowed(self, enrich_lead):
        assert "linkedInUrl" not in enrich_lead.CONTACT_OUTPUT_FIELDS

    def test_company_fields_exclude_disallowed(self, enrich_lead):
        for field in ("industry", "subIndustry", "founded"):
            assert field not in enrich_lead.COMPANY_OUTPUT_FIELDS


class TestZoomInfoEnrichParsing:
    """The matched record is nested: data.result[0].data[0]."""

    def test_first_match_extracts_nested_record(self, enrich_lead):
        record = enrich_lead._first_match(_CONTACT_RESPONSE)
        assert record["firstName"] == "Jane"
        assert record["company"]["id"] == 405977961

    def test_first_match_returns_empty_when_no_result(self, enrich_lead):
        assert enrich_lead._first_match({"success": True, "data": {"result": []}}) == {}

    def test_company_id_pulled_from_nested_company(self, enrich_lead):
        record = enrich_lead._first_match(_CONTACT_RESPONSE)
        assert enrich_lead._company_id_from_contact(record) == 405977961

    def test_company_id_none_when_no_company(self, enrich_lead):
        assert enrich_lead._company_id_from_contact({"firstName": "X"}) is None

    def test_contact_enrich_returns_nested_record(self, enrich_lead, monkeypatch):
        monkeypatch.setattr(
            enrich_lead.http, "request", lambda *a, **k: _FakeResp(200, _CONTACT_RESPONSE)
        )
        contact = enrich_lead._contact_enrich("jane@acme.com", "access-token")
        assert contact["company"]["id"] == 405977961

    def test_company_enrich_returns_nested_record(self, enrich_lead, monkeypatch):
        monkeypatch.setattr(
            enrich_lead.http, "request", lambda *a, **k: _FakeResp(200, _COMPANY_RESPONSE)
        )
        company = enrich_lead._company_enrich(405977961, "access-token")
        assert company["employeeCount"] == 625

    def test_contact_enrich_surfaces_body_on_error(self, enrich_lead, monkeypatch):
        monkeypatch.setattr(
            enrich_lead.http,
            "request",
            lambda *a, **k: _FakeResp(
                400, b'{"error":"OutputFields invalid","invalidOutputFields":["linkedinurl"]}'
            ),
        )
        with pytest.raises(ValueError) as exc:
            enrich_lead._contact_enrich("jane@acme.com", "access-token")
        assert "400" in str(exc.value)
        assert "OutputFields invalid" in str(exc.value)
