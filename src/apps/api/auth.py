"""Auth helpers: HMAC signature validation for webhooks; X-API-Key for tools."""

import base64
import hashlib
import hmac

from fastapi import Header, HTTPException

from .settings import get_secrets


def verify_textus_signature(body_bytes: bytes, signature_hex: str) -> bool:
    """TextUs sends hex-encoded HMAC-SHA256 in the X-TextUs-Signature header."""
    key = get_secrets().textus_webhook_secret
    expected = hmac.new(key.encode(), body_bytes, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature_hex)


def verify_hubspot_signature(body_bytes: bytes, signature_b64: str) -> bool:
    """HubSpot v3 sends base64-encoded HMAC-SHA256 in the X-HubSpot-Signature-v3 header."""
    key = get_secrets().hubspot_webhook_secret
    expected = base64.b64encode(
        hmac.new(key.encode(), body_bytes, hashlib.sha256).digest()
    ).decode()
    return hmac.compare_digest(expected, signature_b64)


async def require_api_key(x_api_key: str = Header(...)):
    expected = get_secrets().agent_api_key
    if not hmac.compare_digest(x_api_key, expected):
        raise HTTPException(status_code=401, detail="invalid api key")
