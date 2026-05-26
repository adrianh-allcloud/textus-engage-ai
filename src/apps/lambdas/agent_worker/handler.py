"""Async AgentCore invocation worker: cancels pending scheduled rows, then calls InvokeAgentRuntime."""

import json
import os

import boto3
from aws_lambda_powertools import Logger, Tracer

from lib.enums import Status
from lib.schemas.messages import Message

AGENTCORE_RUNTIME_ARN = os.environ["AGENTCORE_RUNTIME_ARN"]

logger = Logger()
tracer = Tracer()

agentcore = boto3.client("bedrock-agentcore")


@logger.inject_lambda_context
@tracer.capture_lambda_handler
def handler(event, _context):
    del _context

    lead_id = event["lead_id"]
    message_id = event["message_id"]

    _cancel_pending(lead_id)

    payload = json.dumps({
        "lead_id": lead_id,
        "message_id": message_id,
        "message": event.get("message", ""),
        "timestamp": event.get("timestamp", ""),
    })
    agentcore.invoke_agent_runtime(
        agentRuntimeArn=AGENTCORE_RUNTIME_ARN,
        qualifier="DEFAULT",
        payload=payload,
    )
    return {"status": "ok", "lead_id": lead_id}


def _cancel_pending(lead_id: str) -> None:
    for msg in Message.query(lead_id, filter_condition=(Message.status == Status.SCHEDULED)):
        msg.update(actions=[Message.status.set(Status.CANCELLED)])
