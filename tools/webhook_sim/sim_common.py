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
import sys
from datetime import datetime, timezone
from pathlib import Path

import boto3
import requests

REPO_ROOT = Path(__file__).resolve().parents[2]  # tools/webhook_sim/ → repo root
FIXTURES = REPO_ROOT / "tests" / "events"

DEFAULT_BASE_URL = "https://e66zq2om27.execute-api.us-east-1.amazonaws.com/v1"
DEFAULT_SECRET_NAME = "textus-lead-qual/api-keys"
DEFAULT_REGION = "us-east-1"


def now_z() -> str:
    """Current UTC time, Z-suffixed — the form TextUs sends."""
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def load_detail(fixture_name: str) -> dict:
    """Return the inner `detail` object from a tests/events fixture."""
    return json.loads((FIXTURES / fixture_name).read_text())["detail"]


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
                 signer, marker: str, dry_run: bool) -> int:
    """Sign and POST one webhook. Serialize once and sign the exact bytes sent.
    Returns a process exit code (0 = accepted)."""
    body_bytes = json.dumps(body, separators=(",", ":")).encode()
    sig = signer(body_bytes, secret)

    print(f"\n=== {label} → {url} ===")
    print(f"    {marker}")
    print(f"    {header}: {sig}")
    if dry_run:
        print(f"    [dry-run] body ({len(body_bytes)} bytes): {body_bytes.decode()}")
        return 0

    resp = requests.post(
        url,
        data=body_bytes,
        headers={header: sig, "Content-Type": "application/json"},
        timeout=15,
    )
    print(f"    HTTP {resp.status_code}: {resp.text}")
    if resp.status_code != 200:
        print("    !! expected 200 — webhook was not accepted", file=sys.stderr)
        return 1
    return 0
