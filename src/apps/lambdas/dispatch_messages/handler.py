"""DDB-stream-triggered dispatcher: routes outbound rows to TextUs and inbound rows to agent_worker."""

import json
import os

import boto3
import urllib3
from aws_lambda_powertools import Logger, Tracer

from lib.http import classify_textus_response, TextusResponse
from lib.enums import Direction, Status
from lib.secrets import get_secret_json
from lib.schemas.messages import Message
from lib.time import now_iso

AGENT_WORKER_FUNCTION = os.environ["AGENT_WORKER_FUNCTION"]
SECRETS_NAME = os.environ["SECRETS_NAME"]
TEXTUS_BASE_URL = os.environ.get("TEXTUS_BASE_URL", "https://next.textus.com")

logger = Logger()
tracer = Tracer()

http = urllib3.PoolManager()
# secrets are read on-demand via lib.secrets.get_secret_json
lambda_client = boto3.client("lambda")


@logger.inject_lambda_context
@tracer.capture_lambda_handler
def handler(event, _context):
    del _context  # Lambda signature requires context; we don't read it here.
    failures: list[dict] = []
    for record in event.get("Records", []):
        try:
            _process(record)
        except Exception:
            logger.exception(
                "dispatch failed",
                extra={"event_id": record.get("eventID")},
            )
            sequence_number = record.get("dynamodb", {}).get("SequenceNumber")
            if sequence_number:
                failures.append({"itemIdentifier": sequence_number})
            else:
                # Defensive: if we can't isolate the failing record, fail
                # the whole batch so the ESM can bisect/retry/DLQ.
                raise
    return {"batchItemFailures": failures}


def _process(pipe_event: dict) -> None:
    event_name = pipe_event.get("eventName")
    if event_name not in ("INSERT", "MODIFY"):
        return

    new_image = pipe_event.get("dynamodb", {}).get("NewImage")
    if not new_image:
        return

    direction = new_image.get("direction", {}).get("S")
    status = new_image.get("status", {}).get("S")
    lead_id = new_image.get("lead_id", {}).get("S")
    message_id = new_image.get("message_id", {}).get("S")

    if not (direction and status and lead_id and message_id):
        return

    if direction == Direction.OUTBOUND and status == Status.SENDING:
        _send_outbound(lead_id, message_id)
    elif direction == Direction.INBOUND and status == Status.RECEIVED:
        _route_inbound(lead_id, message_id, new_image)


def _send_outbound(lead_id: str, message_id: str) -> None:
    # Refetch the row to (a) read the current typed state, and (b) provide
    # idempotency — if status has already moved past `sending`, skip.
    msg = Message.get(lead_id, message_id)
    if msg.status != Status.SENDING:
        logger.info(
            "outbound row no longer in sending; skipping",
            extra={"lead_id": lead_id, "message_id": message_id, "status": msg.status},
        )
        return

    secret = get_secret_json(SECRETS_NAME)
    api_key = secret["textus_api_key"]
    account_slug = secret.get("textus_account_slug", "")
    try:
        resp = http.request(
            "POST",
            f"{TEXTUS_BASE_URL}/{account_slug}/messages",
            body=json.dumps({"to": lead_id, "body": msg.body, "channel": "sms"}).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/vnd.textus+jsonld",
            },
            timeout=urllib3.Timeout(connect=5, read=20),
        )
    except urllib3.exceptions.HTTPError as e:
        msg.update(actions=[
            Message.status.set(Status.FAILED),
            Message.failure_reason.set(f"network: {e}"),
        ])
        raise  # let SQS retry — transient network errors should not be terminal

    outcome = classify_textus_response(resp)
    if outcome is TextusResponse.SUCCESS:
        try:
            data = json.loads(resp.data.decode())
        except json.JSONDecodeError:
            data = {}
        # Overwrite timestamp with the actual send moment — for scheduled
        # rows it was previously the planned-send time; now that the
        # message is on the wire, set it to the real send instant so
        # the conversation timeline (lead-timestamp-index GSI) reflects
        # when the recipient actually saw the message.
        msg.update(actions=[
            Message.status.set(data.get("deliveryState", Status.SENT)),
            Message.textus_message_id.set(data.get("id", "")),
            Message.timestamp.set(now_iso()),
        ])
        _chain_next(msg)
    elif outcome is TextusResponse.REJECTED:
        msg.update(actions=[
            Message.status.set(Status.REJECTED),
            Message.failure_reason.set(f"TextUs HTTP {resp.status}"),
        ])
    else:
        # RETRY (5xx) or UNKNOWN (3xx etc.) — let SQS retry
        msg.update(actions=[
            Message.status.set(Status.FAILED),
            Message.failure_reason.set(f"TextUs HTTP {resp.status}"),
        ])
        raise RuntimeError(f"TextUs returned {resp.status}")


def _chain_next(sent_msg: Message) -> None:
    """Write the next scheduled row from next_schedules[0] if any remain."""
    if not sent_msg.next_schedules:
        return
    head, rest = sent_msg.next_schedules[0], sent_msg.next_schedules[1:]
    Message(
        lead_id=sent_msg.lead_id,
        timestamp=head.strftime("%Y-%m-%dT%H:%M:%S.%f+0000"),
        direction=Direction.OUTBOUND,
        status=Status.SCHEDULED,
        body=sent_msg.body,
        next_schedules=rest if rest else None,
    ).save()


def _route_inbound(lead_id: str, message_id: str, new_image: dict) -> None:
    payload = {
        "lead_id": lead_id,
        "message_id": message_id,
        "message": new_image.get("body", {}).get("S", ""),
        "timestamp": new_image.get("timestamp", {}).get("S", ""),
    }
    lambda_client.invoke(
        FunctionName=AGENT_WORKER_FUNCTION,
        InvocationType="Event",
        Payload=json.dumps(payload).encode("utf-8"),
    )


