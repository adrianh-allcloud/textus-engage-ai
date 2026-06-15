#!/usr/bin/env python3
"""Simulate a signed HubSpot MQL webhook against the deployed API → creates a lead profile.

Builds the body from tools/webhook_sim/payloads/hubspot_mql.json (a sim-owned payload,
independent of the test fixtures — edit it freely, e.g. a real email for ZoomInfo
matching), substitutes the target phone (the canonical lead_id), randomizes vid/objectId
so the vid-based idempotency key is fresh each run, HMAC-signs the exact bytes, and POSTs
to /webhooks/hubspot.

Examples:
  python tools/webhook_sim/sim_mql.py --phone +1XXXXXXXXXX
  python tools/webhook_sim/sim_mql.py --phone +13035551234 --dry-run
"""

import argparse
import secrets as _secrets

import sim_common as C


def build_body(phone: str) -> dict:
    """HubSpot MQL detail: lead_id is properties.phone.value; vid/objectId randomized."""
    detail = C.load_payload("hubspot_mql.json")
    vid = _secrets.randbelow(9_000_000) + 1_000_000
    detail["vid"] = vid
    detail["objectId"] = vid
    detail["eventId"] = f"evt_sim_{_secrets.token_hex(4)}"
    detail["properties"]["phone"]["value"] = phone
    return detail


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    C.add_common_args(p)
    args = p.parse_args()
    C.require_e164(p, args.phone)

    secret = C.fetch_secret("hubspot_webhook_secret", args.secret_name, args.region)
    body = build_body(args.phone)
    return C.send_webhook(
        label="HUBSPOT",
        url=f"{args.base_url}/webhooks/hubspot",
        header="X-HubSpot-Signature-v3",
        body=body,
        secret=secret,
        signer=C.sign_b64,
        marker=f"lead_id={args.phone} vid={body['vid']}",
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    raise SystemExit(main())
