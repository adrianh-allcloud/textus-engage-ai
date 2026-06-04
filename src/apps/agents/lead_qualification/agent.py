"""Lead-qualification SMS agent (AgentCore runtime entrypoint)."""

import uuid

from strands import Agent
from strands.models import BedrockModel
from bedrock_agentcore.runtime import BedrockAgentCoreApp

from lib.enums import Direction, Status
from lib.schemas.leads import Lead
from lib.schemas.messages import Message
from lib.time import now_iso

from apps.agents.lead_qualification.tools import build_tools

# Regional inference profile (not the `global.*` default) — global profiles
# don't expose CountTokens, which Strands calls before every turn for
# context-window accounting. Haiku also fits SMS latency/cost better than
# Sonnet for short conversational turns.
MODEL_ID = "us.anthropic.claude-haiku-4-5-20251001-v1:0"

app = BedrockAgentCoreApp()

HISTORY_LIMIT = 20

SYSTEM_PROMPT_BASE = """You are TextUs's SMS-based lead-qualification chatbot.

Your final text response IS the SMS that gets sent to the lead. Don't
quote yourself, don't prefix with "Reply:" — just write the message body.

If (and only if) the lead said something like "let me think about it" or
"check back tomorrow", you may also schedule a follow-up nudge via the
`schedule_message` tool. To compute the absolute UTC send time, call
`current_time` first (it returns ISO-8601), then use `calculator` to do
the date-delta arithmetic. Use `calculator` for any other numeric work.

Tone rules:
  - Conversational, brief, one SMS per inbound turn. Don't double-text.
  - If the lead asks to stop / opt out / unsubscribe: respond with a short
    confirmation and do NOT schedule anything.
  - Don't invent facts about pricing, contracts, or commitments — defer to
    a human rep if the lead pushes for specifics you don't have.

Answering factual questions:
  - Before answering any factual question about TextUs (features, setup, 10DLC /
    compliance, pricing specifics), call `search_knowledge_base` with a focused
    query and answer ONLY from what it returns.
  - If it returns "no relevant articles found" or an error, do not guess — give a
    brief reply and defer to a human rep.
  - Keep answers SMS-short; paraphrase, don't paste. Mention a source naturally
    only if it helps; never dump URLs.

Use the lead profile and recent conversation below as your authoritative
context. The latest message in the conversation is the one you must respond to.
"""


def _load_history(lead_id: str, current_message_id: str | None) -> list[dict]:
    """Oldest-first Bedrock chat history, excluding the current inbound row."""
    rows = list(
        Message.lead_timestamp_index.query(
            lead_id, scan_index_forward=False, limit=HISTORY_LIMIT
        )
    )
    rows.reverse()  # chronological for the LLM
    messages = []
    for m in rows:
        if current_message_id and m.message_id == current_message_id:
            continue
        role = "user" if m.direction == Direction.INBOUND else "assistant"
        messages.append({"role": role, "content": [{"text": m.body or ""}]})
    return messages


def _profile_blurb(lead_id: str) -> str:
    try:
        lead = Lead.get(lead_id)
    except Lead.DoesNotExist:
        return "\n\n(No lead profile on file — treat as a cold inbound.)"
    parts = [
        f"name: {(lead.first_name or '') + ' ' + (lead.last_name or '')}".strip(),
        f"email: {lead.email or '?'}",
        f"status: {lead.status or '?'}",
    ]
    return "\n\nLead profile:\n  " + "\n  ".join(parts)


@app.entrypoint
async def invoke(payload=None):
    try:
        if not payload or not payload.get("lead_id"):
            return {"status": "error", "error": "payload missing lead_id"}

        lead_id: str = payload["lead_id"]
        inbound_body: str = payload.get("message", "") or ""
        current_message_id: str | None = payload.get("message_id")

        history = _load_history(lead_id, current_message_id)
        system_prompt = SYSTEM_PROMPT_BASE + _profile_blurb(lead_id)

        agent = Agent(
            model=BedrockModel(model_id=MODEL_ID),
            system_prompt=system_prompt,
            name="LeadQualificationAgent",
            tools=build_tools(lead_id),
            messages=history,
        )
        result = agent(inbound_body or "(no body)")

        text = ""
        if getattr(result, "message", None):
            content = result.message.get("content") or []
            if content and isinstance(content[0], dict):
                text = content[0].get("text", "")

        if text.strip():
            Message(
                lead_id=lead_id,
                message_id=str(uuid.uuid4()),
                timestamp=now_iso(),
                direction=Direction.OUTBOUND,
                status=Status.SENDING,
                body=text,
            ).save()

        return {
            "status": "success",
            "lead_id": lead_id,
            "response_text": text,
        }

    except Exception as e:
        return {"status": "error", "error": str(e)}


if __name__ == "__main__":
    app.run()
