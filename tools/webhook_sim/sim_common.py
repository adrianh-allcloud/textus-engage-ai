"""Shared helpers for the webhook simulation scripts (simulate_sms / simulate_mql).

Signing matches src/apps/api/auth.py:
  TextUs   X-TextUs-Signature     = hex(HMAC-SHA256(secret, body))
  HubSpot  X-HubSpot-Signature-v3 = base64(HMAC-SHA256(secret, body))

The webhook POST body is the inner `detail` object of each tests/events fixture —
the API's WebhookPublisher wraps that body as the EventBridge event `detail`.
"""

import base64
import hashlib
import hmac
import json
import secrets as _secrets
import sys
from datetime import datetime, timezone
from pathlib import Path

import boto3
import requests

REPO_ROOT = Path(__file__).resolve().parents[2]  # tools/webhook_sim/ → repo root
FIXTURES = REPO_ROOT / "tests" / "events"
# Sim-owned request bodies, decoupled from the tests/events fixtures so that
# customizing a sim run (e.g. a real email for ZoomInfo matching) never alters
# the inputs the unit tests assert against.
PAYLOADS = Path(__file__).resolve().parent / "payloads"

DEFAULT_BASE_URL = "https://e66zq2om27.execute-api.us-east-1.amazonaws.com/v1"
DEFAULT_SECRET_NAME = "textus-lead-qual/api-keys"
DEFAULT_REGION = "us-east-1"


def now_z() -> str:
    """Current UTC time, Z-suffixed — the form TextUs sends."""
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def load_detail(fixture_name: str) -> dict:
    """Return the inner `detail` object from a tests/events fixture."""
    return json.loads((FIXTURES / fixture_name).read_text())["detail"]


def load_payload(name: str) -> dict:
    """Return the inner `detail` object from a sim-owned payload (tools/webhook_sim/payloads/).

    Edit these freely for sim runs — they are independent of the test fixtures.
    """
    return json.loads((PAYLOADS / name).read_text())["detail"]


def build_textus_body(phone: str, message: str) -> dict:
    """TextUs inbound-SMS `detail` with the given phone as lead_id and a fresh
    message id so each turn's [id, status] idempotency key is unique. direction
    'in' normalizes to inbound so the agent responds."""
    detail = load_detail("textus_sms_inbound.json")
    now = now_z()

    conv = detail["conversation"]
    conv["phoneNumber"] = phone
    conv["formattedPhoneNumber"] = phone
    contact = conv.get("assignedContact") or {}
    members = (contact.get("phones") or {}).get("members") or []
    if members:
        members[0]["phoneNumber"] = phone

    detail["timestamp"] = now
    msg = detail["message"]
    msg["id"] = f"/messages/SIM-{_secrets.token_hex(6)}"
    msg["direction"] = "in"
    msg["status"] = "received"
    msg["body"] = message
    msg["displayTimestamp"] = now
    msg["timelinePosition"] = now
    return detail


def fetch_secret(key: str, secret_name: str, region: str) -> str:
    """Read one field from the api_keys Secrets Manager secret."""
    client = boto3.client("secretsmanager", region_name=region)
    data = json.loads(client.get_secret_value(SecretId=secret_name)["SecretString"])
    return data[key]


def sign_hex(body: bytes, secret: str) -> str:
    return hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def sign_b64(body: bytes, secret: str) -> str:
    return base64.b64encode(hmac.new(secret.encode(), body, hashlib.sha256).digest()).decode()


def add_common_args(parser) -> None:
    """Register the args every simulator shares."""
    parser.add_argument("--phone", required=True,
                        help="E.164 phone number used as lead_id (e.g. +13035551234)")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--secret-name", default=DEFAULT_SECRET_NAME)
    parser.add_argument("--region", default=DEFAULT_REGION)
    parser.add_argument("--dry-run", action="store_true",
                        help="Print the signed request without sending")


def require_e164(parser, phone: str) -> None:
    if not phone.startswith("+"):
        parser.error("--phone must be E.164 (start with +)")


def send_webhook(*, label: str, url: str, header: str, body: dict, secret: str,
                 signer, marker: str, dry_run: bool, quiet: bool = False) -> int:
    """Sign and POST one webhook. Serialize once and sign the exact bytes sent.
    Returns a process exit code (0 = accepted). quiet suppresses all stdout."""
    body_bytes = json.dumps(body, separators=(",", ":")).encode()
    sig = signer(body_bytes, secret)

    if not quiet:
        print(f"\n=== {label} → {url} ===")
        print(f"    {marker}")
        print(f"    {header}: {sig}")
    if dry_run:
        if not quiet:
            print(f"    [dry-run] body ({len(body_bytes)} bytes): {body_bytes.decode()}")
        return 0

    resp = requests.post(
        url,
        data=body_bytes,
        headers={header: sig, "Content-Type": "application/json"},
        timeout=15,
    )
    if not quiet:
        print(f"    HTTP {resp.status_code}: {resp.text}")
    if resp.status_code != 200:
        if not quiet:
            print("    !! expected 200 — webhook was not accepted", file=sys.stderr)
        return 1
    return 0
