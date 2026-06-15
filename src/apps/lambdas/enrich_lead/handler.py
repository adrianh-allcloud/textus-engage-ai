"""ZoomInfo lead enrichment Lambda triggered by EventBridge lead.created events."""

import json
import os
import time
from datetime import datetime, timezone

import jwt
import urllib3
from aws_lambda_powertools import Logger, Tracer
from lib.secrets import get_secret_json
from lib.schemas.leads import Lead

logger = Logger()
tracer = Tracer()

SECRETS_NAME = os.environ["SECRETS_NAME"]

ZOOMINFO_BASE_URL = os.environ.get("ZOOMINFO_BASE_URL", "https://api.zoominfo.com")

# Contact Enrich output fields. ZoomInfo 400s the WHOLE request if any field is
# disallowed on the account's tier, so only request permitted fields. (This
# account disallows linkedInUrl.) companyId/companyName come back nested under
# the record's "company" object rather than as top-level fields.
CONTACT_OUTPUT_FIELDS = [
    "firstName", "lastName", "email", "phone", "mobilePhone",
    "jobTitle", "jobFunction", "managementLevel",
    "companyId", "companyName",
    "city", "state", "country",
]

# Company Enrich output fields. (This account disallows industry, subIndustry,
# founded — requesting them 400s the request.)
COMPANY_OUTPUT_FIELDS = [
    "id", "name", "website", "domainList",
    "revenue", "employeeCount",
    "city", "state", "country",
    "ticker",
]

http = urllib3.PoolManager(retries=urllib3.util.Retry(total=2, backoff_factor=0.5))

# JWT token cache — reused across warm invocations, refresh at 55 min
_jwt_cache = {"token": None, "expires_at": 0}
JWT_REFRESH_SECONDS = 55 * 60

# ZoomInfo PKI auth: the client signs a short-lived RS256 JWT with its private
# key and presents it as a bearer to /authenticate, which returns the access
# JWT. (The account is provisioned for PKI — client_id + private_key — not for
# username/password basic auth.)
ZOOMINFO_AUTH_AUDIENCE = "enterprise_api"
ZOOMINFO_AUTH_ISSUER = "api-client@zoominfo.com"
CLIENT_JWT_TTL_SECONDS = 5 * 60


@logger.inject_lambda_context
@tracer.capture_lambda_handler
def handler(event, context):
    detail = event.get("detail", {})
    if isinstance(detail, str):
        detail = json.loads(detail)

    lead_id = detail.get("lead_id")
    if not lead_id:
        logger.error("No lead_id in event")
        raise ValueError("Missing lead_id in lead.created event")

    logger.info("Enriching lead", extra={"lead_id": lead_id})

    # Fetch lead profile to get enrichment inputs
    try:
        lead = Lead.get(lead_id)
    except Lead.DoesNotExist:
        logger.error("Lead not found", extra={"lead_id": lead_id})
        raise ValueError(f"Lead {lead_id} not found in DynamoDB")

    email = lead.email or ""
    if not email:
        logger.warning("No email for enrichment — skipping ZoomInfo", extra={"lead_id": lead_id})
        _update_enrichment_status(lead_id, "skipped_no_email", {})
        return {"statusCode": 200, "body": json.dumps({"lead_id": lead_id, "enrichment_status": "skipped_no_email"})}

    secrets = get_secret_json(SECRETS_NAME)

    try:
        jwt_token = _get_jwt_token(
            username=secrets.get("zoominfo_username", ""),
            client_id=secrets.get("zoominfo_client_id", ""),
            private_key=secrets.get("zoominfo_private_key", ""),
        )

        # Step 1: Contact Enrich — match by email
        contact_data = _contact_enrich(email, jwt_token)

        # Step 2: Company Enrich — companyId is nested in the contact record's
        # "company" object (no top-level companyId is returned).
        company_data = {}
        company_id = _company_id_from_contact(contact_data)
        if company_id:
            company_data = _company_enrich(company_id, jwt_token)

        enrichment = {
            "enrichment_source": "zoominfo",
            "enriched_at": datetime.now(timezone.utc).isoformat(),
            "contact": contact_data,
            "company": company_data,
        }
        enrichment_status = "completed"
        logger.info("ZoomInfo enrichment successful", extra={"lead_id": lead_id})

    except urllib3.exceptions.HTTPError as e:
        logger.exception("ZoomInfo HTTP error", extra={"lead_id": lead_id})
        enrichment = {"error": str(e)}
        enrichment_status = "failed"
    except (json.JSONDecodeError, KeyError, ValueError) as e:
        logger.exception("ZoomInfo response parsing error", extra={"lead_id": lead_id})
        enrichment = {"error": str(e)}
        enrichment_status = "failed"

    _update_enrichment_status(lead_id, enrichment_status, enrichment)

    return {"statusCode": 200, "body": json.dumps({"lead_id": lead_id, "enrichment_status": enrichment_status})}


def _update_enrichment_status(lead_id: str, status: str, data: dict):
    Lead(lead_id=lead_id).update(actions=[
        Lead.enrichment_status.set(status),
        Lead.enrichment_data.set(json.dumps(data)),  # JSON string for backward compat
        Lead.updated_at.set(datetime.now(timezone.utc)),
    ])


def _build_client_jwt(username: str, client_id: str, private_key: str) -> str:
    """Self-sign the short-lived RS256 client assertion ZoomInfo PKI expects."""
    now = int(time.time())
    claims = {
        "aud": ZOOMINFO_AUTH_AUDIENCE,
        "iss": ZOOMINFO_AUTH_ISSUER,
        "username": username,
        "client_id": client_id,
        "iat": now,
        "exp": now + CLIENT_JWT_TTL_SECONDS,
    }
    return jwt.encode(claims, private_key, algorithm="RS256", headers={"typ": "JWT"})


@tracer.capture_method
def _get_jwt_token(username: str, client_id: str, private_key: str) -> str:
    """Exchange a self-signed client JWT for an access token (cached 55 min; valid 60)."""
    now = time.time()
    if _jwt_cache["token"] and now < _jwt_cache["expires_at"]:
        return _jwt_cache["token"]

    logger.info("Authenticating with ZoomInfo")
    client_jwt = _build_client_jwt(username, client_id, private_key)
    resp = http.request(
        "POST",
        f"{ZOOMINFO_BASE_URL}/authenticate",
        headers={
            "Authorization": f"Bearer {client_jwt}",
            "Content-Type": "application/json",
            "cache-control": "no-cache",
        },
    )

    if resp.status != 200:
        body = resp.data.decode("utf-8", "replace")[:300] if resp.data else ""
        raise ValueError(f"ZoomInfo auth failed: HTTP {resp.status}: {body}")

    data = json.loads(resp.data.decode("utf-8"))
    token = data.get("jwt", "")
    if not token:
        raise ValueError("No JWT in ZoomInfo auth response")

    _jwt_cache["token"] = token
    _jwt_cache["expires_at"] = now + JWT_REFRESH_SECONDS
    logger.info("ZoomInfo JWT acquired")
    return token


def _first_match(payload: dict) -> dict:
    """Extract the first matched record from a ZoomInfo enrich response.

    Shape: {"data": {"result": [{"data": [{<record>}], "matchStatus": ...}]}}.
    Returns {} when there is no match.
    """
    result = (payload.get("data") or {}).get("result") or []
    if not result:
        return {}
    records = result[0].get("data") or []
    return records[0] if records else {}


def _company_id_from_contact(contact: dict):
    """ZoomInfo nests the company under the contact record (no top-level id)."""
    return (contact.get("company") or {}).get("id")


@tracer.capture_method
def _contact_enrich(email: str, jwt_token: str) -> dict:
    body = {
        "matchPersonInput": [{"emailAddress": email}],
        "outputFields": CONTACT_OUTPUT_FIELDS,
    }

    resp = http.request(
        "POST",
        f"{ZOOMINFO_BASE_URL}/enrich/contact",
        body=json.dumps(body),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {jwt_token}",
        },
    )

    if resp.status != 200:
        detail = resp.data.decode("utf-8", "replace")[:300] if resp.data else ""
        raise ValueError(f"ZoomInfo contact enrich failed: HTTP {resp.status}: {detail}")

    contact = _first_match(json.loads(resp.data.decode("utf-8")))
    if not contact:
        logger.warning("No ZoomInfo contact match found")
    return contact


@tracer.capture_method
def _company_enrich(company_id: int, jwt_token: str) -> dict:
    body = {
        "matchCompanyInput": [{"companyId": company_id}],
        "outputFields": COMPANY_OUTPUT_FIELDS,
    }

    resp = http.request(
        "POST",
        f"{ZOOMINFO_BASE_URL}/enrich/company",
        body=json.dumps(body),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {jwt_token}",
        },
    )

    if resp.status != 200:
        detail = resp.data.decode("utf-8", "replace")[:300] if resp.data else ""
        raise ValueError(f"ZoomInfo company enrich failed: HTTP {resp.status}: {detail}")

    company = _first_match(json.loads(resp.data.decode("utf-8")))
    if not company:
        logger.warning("No ZoomInfo company match found")
    return company
