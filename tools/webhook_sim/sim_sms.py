#!/usr/bin/env python3
"""Simulate a signed inbound TextUs SMS webhook against the deployed API.

Builds the body from tests/events/textus_sms_inbound.json, substitutes the target
phone, randomizes message.id so the [id, status] idempotency key is fresh each run,
HMAC-signs the exact bytes, and POSTs to /webhooks/textus.

WARNING: against the live endpoint this flows all the way through the agent and
dispatch-messages sends a REAL outbound SMS to --phone.

Examples:
  python tools/webhook_sim/sim_sms.py --phone +1XXXXXXXXXX --message "Hi, interested in a demo"
  python tools/webhook_sim/sim_sms.py --phone +13035551234 --dry-run
"""

import argparse

import sim_common as C


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    C.add_common_args(p)
    p.add_argument("--message", default="Hi, I saw your demo page and I'm interested in TextUs for our sales team.",
                   help="Inbound SMS body")
    args = p.parse_args()
    C.require_e164(p, args.phone)

    secret = C.fetch_secret("textus_webhook_secret", args.secret_name, args.region)
    body = C.build_textus_body(args.phone, args.message)
    return C.send_webhook(
        label="TEXTUS",
        url=f"{args.base_url}/webhooks/textus",
        header="X-TextUs-Signature",
        body=body,
        secret=secret,
        signer=C.sign_hex,
        marker=f"lead_id={args.phone} message.id={body['message']['id']}",
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    raise SystemExit(main())
