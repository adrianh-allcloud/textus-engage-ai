"""Tests for chat-cli stream parsing/reading."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "chat-cli"))

LEAD = "+19282237633"


def _rec(event_name, *, lead=LEAD, direction="outbound", body="hi",
         status="sending", ts="2026-06-05T14:00:00.000000+0000", mid="m1"):
    return {
        "eventName": event_name,
        "dynamodb": {"NewImage": {
            "lead_id": {"S": lead},
            "message_id": {"S": mid},
            "direction": {"S": direction},
            "body": {"S": body},
            "status": {"S": status},
            "timestamp": {"S": ts},
        }},
    }


def test_parse_outbound_insert_is_new():
    from stream_reader import _parse_outbound
    ev = _parse_outbound(_rec("INSERT", body="Hi Jane!"), LEAD)
    assert ev is not None
    assert ev.is_new is True
    assert ev.body == "Hi Jane!"
    assert ev.message_id == "m1"
    assert ev.status == "sending"


def test_parse_outbound_modify_not_new():
    from stream_reader import _parse_outbound
    ev = _parse_outbound(_rec("MODIFY", status="delivered"), LEAD)
    assert ev is not None and ev.is_new is False and ev.status == "delivered"


def test_parse_outbound_ignores_inbound():
    from stream_reader import _parse_outbound
    assert _parse_outbound(_rec("INSERT", direction="inbound"), LEAD) is None


def test_parse_outbound_ignores_other_lead():
    from stream_reader import _parse_outbound
    assert _parse_outbound(_rec("INSERT", lead="+10000000000"), LEAD) is None


def test_parse_outbound_ignores_remove_and_no_image():
    from stream_reader import _parse_outbound
    assert _parse_outbound(_rec("REMOVE"), LEAD) is None
    assert _parse_outbound({"eventName": "INSERT", "dynamodb": {}}, LEAD) is None


class _FakeStreams:
    def __init__(self, records):
        self._records = records
        self.calls = 0

    def get_records(self, ShardIterator, Limit=100):
        self.calls += 1
        if self.calls == 1:
            return {"Records": self._records, "NextShardIterator": "it-1"}
        return {"Records": [], "NextShardIterator": "it-1"}


def test_poll_once_enqueues_outbound_reply():
    from stream_reader import MessageStreamReader
    fake = _FakeStreams([
        _rec("INSERT", body="Hi Jane!", mid="m1"),
        _rec("INSERT", direction="inbound", mid="m2"),   # filtered out
    ])
    r = MessageStreamReader("tbl", LEAD, "us-east-1",
                            dynamodb_client=object(), streams_client=fake)
    iters = r._poll_once({"shard-1": "it-0"})
    assert iters["shard-1"] == "it-1"
    ev = r.events.get_nowait()
    assert ev.body == "Hi Jane!" and ev.is_new is True
    assert r.events.empty()  # the inbound record was filtered out


def test_parse_command():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent / "chat-cli"))
    from chat import parse_command

    assert parse_command("how are you") == ("turn", "how are you")
    assert parse_command("   ") == ("noop", "")
    assert parse_command("/quit") == ("quit", "")
    assert parse_command("/q") == ("quit", "")
    assert parse_command("/fresh") == ("fresh", "")
    assert parse_command("/history 20") == ("history", "20")
    assert parse_command("/help") == ("help", "")
    assert parse_command("/bogus") == ("help", "")
