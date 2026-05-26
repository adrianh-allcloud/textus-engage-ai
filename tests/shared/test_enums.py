from lib.enums import Direction, Status


def test_direction_values():
    assert Direction.INBOUND == "inbound"
    assert Direction.OUTBOUND == "outbound"


def test_status_outbound_values():
    assert Status.SCHEDULED == "scheduled"
    assert Status.SENDING == "sending"
    assert Status.SENT == "sent"
    assert Status.DELIVERED == "delivered"
    assert Status.REJECTED == "rejected"
    assert Status.FAILED == "failed"
    assert Status.CANCELLED == "cancelled"


def test_status_inbound_values():
    assert Status.RECEIVED == "received"
