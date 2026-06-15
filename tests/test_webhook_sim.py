"""Tests for shared webhook-sim helpers in tools/webhook_sim/sim_common.py."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "tools" / "webhook_sim"))


def test_build_textus_body_substitutes_phone_and_randomizes_id():
    from sim_common import build_textus_body

    a = build_textus_body("+19998887777", "hello there")
    assert a["conversation"]["phoneNumber"] == "+19998887777"
    assert a["conversation"]["formattedPhoneNumber"] == "+19998887777"
    assert a["conversation"]["assignedContact"]["phones"]["members"][0]["phoneNumber"] == "+19998887777"
    assert a["message"]["direction"] == "in"
    assert a["message"]["status"] == "received"
    assert a["message"]["body"] == "hello there"
    assert a["message"]["id"].startswith("/messages/SIM-")

    b = build_textus_body("+19998887777", "again")
    assert a["message"]["id"] != b["message"]["id"]


def test_sim_mql_build_body_substitutes_phone_and_reads_sim_payload():
    """sim_mql builds from its OWN committed payload (decoupled from the
    tests/events fixture), substitutes the phone, and randomizes vid/objectId."""
    import json

    import sim_common
    import sim_mql

    body = sim_mql.build_body("+19998887777")
    assert body["properties"]["phone"]["value"] == "+19998887777"
    assert body["vid"] == body["objectId"]
    assert 1_000_000 <= body["vid"] < 10_000_000

    # It reads the sim-owned payload, not the shared test fixture.
    payload = json.loads((sim_common.PAYLOADS / "hubspot_mql.json").read_text())["detail"]
    assert body["properties"]["email"]["value"] == payload["properties"]["email"]["value"]


def test_send_webhook_quiet_dry_run_is_silent(capsys):
    from sim_common import send_webhook, sign_hex

    rc = send_webhook(
        label="TEXTUS", url="http://example/webhooks/textus", header="X-TextUs-Signature",
        body={"a": 1}, secret="s", signer=sign_hex, marker="m", dry_run=True, quiet=True,
    )
    assert rc == 0
    assert capsys.readouterr().out == ""
