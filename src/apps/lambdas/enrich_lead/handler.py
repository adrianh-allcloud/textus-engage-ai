"""ZoomInfo lead enrichment Lambda triggered by EventBridge lead.created events."""

import json
import os
import time
from datetime import datetime, timezone

import urllib3
from aws_lambda_powertools import Logger, Tracer
from lib.secrets import get_secret_json
from lib.schemas.leads import Lead

logger = Logger()
tracer = Tracer()

SECRETS_NAME = os.environ["SECRETS_NAME"]

ZOOMINFO_BASE_URL = os.environ.get("ZOOMINFO_BASE_URL", "https://api.zoominfo.com")

# Contact Enrich output fields — adjust based on TextUs's ZoomInfo tier
CONTACT_OUTPUT_FIELDS = [
    "firstName", "lastName", "email", "phone", "mobilePhone",
    "jobTitle", "jobFunction", "managementLevel",
    "companyId", "companyName",
    "city", "state", "country",
    "linkedInUrl",
]

# Company Enrich output fields
COMPANY_OUTPUT_FIELDS = [
    "id", "name", "website", "domainList",
    "revenue", "employeeCount",
    "industry", "subIndustry",
    "city", "state", "country",
    "ticker", "founded",
]

http = urllib3.PoolManager(retries=urllib3.util.Retry(total=2, backoff_factor=0.5))

# JWT token cache — reused across warm invocations, refresh at 55 min
_jwt_cache = {"token": None, "expires_at": 0}
JWT_REFRESH_SECONDS = 55 * 60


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
            password=secrets.get("zoominfo_password", ""),
        )

        # Step 1: Contact Enrich — match by email
        contact_data = _contact_enrich(email, jwt_token)

        # Step 2: Company Enrich — match by companyId from contact result
        company_data = {}
        company_id = contact_data.get("companyId")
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


@tracer.capture_method
def _get_jwt_token(username: str, password: str) -> str:
    """Cached for 55 min (ZoomInfo JWT valid for 60 min)."""
    now = time.time()
    if _jwt_cache["token"] and now < _jwt_cache["expires_at"]:
        return _jwt_cache["token"]

    logger.info("Authenticating with ZoomInfo")
    resp = http.request(
        "POST",
        f"{ZOOMINFO_BASE_URL}/authenticate",
        body=json.dumps({"username": username, "password": password}),
        headers={"Content-Type": "application/json"},
    )

    if resp.status != 200:
        raise ValueError(f"ZoomInfo auth failed: HTTP {resp.status}")

    data = json.loads(resp.data.decode("utf-8"))
    token = data.get("jwt", "")
    if not token:
        raise ValueError("No JWT in ZoomInfo auth response")

    _jwt_cache["token"] = token
    _jwt_cache["expires_at"] = now + JWT_REFRESH_SECONDS
    logger.info("ZoomInfo JWT acquired")
    return token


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
        raise ValueError(f"ZoomInfo contact enrich failed: HTTP {resp.status}")

    data = json.loads(resp.data.decode("utf-8"))

    # Response contains a "data" array with matched results
    results = data.get("data", [])
    if not results:
        logger.warning("No ZoomInfo contact match found")
        return {}

    return results[0]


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
        raise ValueError(f"ZoomInfo company enrich failed: HTTP {resp.status}")

    data = json.loads(resp.data.decode("utf-8"))

    results = data.get("data", [])
    if not results:
        logger.warning("No ZoomInfo company match found")
        return {}

    return results[0]
