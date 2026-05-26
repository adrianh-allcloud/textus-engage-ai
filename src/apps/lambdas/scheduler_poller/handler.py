"""EventBridge-scheduled poller: flips status=scheduled rows to sending when their timestamp has passed."""

from aws_lambda_powertools import Logger, Tracer
from pynamodb.exceptions import UpdateError

from lib.enums import Status
from lib.schemas.messages import Message
from lib.time import now_iso

logger = Logger()
tracer = Tracer()

QUERY_LIMIT = 100  # cap per run; if the backlog is bigger, the next 1-minute run picks up the rest


@logger.inject_lambda_context
@tracer.capture_lambda_handler
def handler(_event, _context):
    # Lambda signature requires (event, context); this handler is a pure tick.
    now_str = now_iso()

    flipped = 0
    skipped = 0
    errors = 0

    for row in Message.scheduled_send_index.query(
        Status.SCHEDULED,
        range_key_condition=Message.timestamp <= now_str,
        limit=QUERY_LIMIT,
    ):
        try:
            if _flip_to_sending(row.lead_id, row.message_id):
                flipped += 1
            else:
                skipped += 1
        except Exception:
            logger.exception(
                "scheduled-send-index row update failed",
                extra={"lead_id": getattr(row, "lead_id", None), "message_id": getattr(row, "message_id", None)},
            )
            errors += 1

    logger.info(
        "scheduler poller pass complete",
        extra={"flipped": flipped, "skipped": skipped, "errors": errors, "now": now_str},
    )
    return {"flipped": flipped}


def _flip_to_sending(lead_id: str, message_id: str) -> bool:
    """Conditionally flip status=scheduled → sending. Returns True on flip."""
    try:
        Message(lead_id=lead_id, message_id=message_id).update(
            actions=[Message.status.set(Status.SENDING)],
            condition=Message.status == Status.SCHEDULED,
        )
        return True
    except UpdateError as e:
        # Condition failed → row already moved past `scheduled` (race).
        if e.cause_response_code == "ConditionalCheckFailedException":
            return False
        raise
