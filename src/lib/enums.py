"""String-constant classes for message direction and lifecycle status."""


class Direction:
    INBOUND = "inbound"
    OUTBOUND = "outbound"


class Status:
    """Lifecycle state of a message."""

    # Outbound
    SCHEDULED = "scheduled"
    SENDING = "sending"
    SENT = "sent"
    DELIVERED = "delivered"
    REJECTED = "rejected"
    FAILED = "failed"
    CANCELLED = "cancelled"

    # Inbound
    RECEIVED = "received"
