"""Lead-qualification SMS agent (AgentCore runtime entrypoint)."""

import uuid

from strands import Agent
from strands.models import BedrockModel
from bedrock_agentcore.runtime import BedrockAgentCoreApp

from lib.enums import Direction, Status
from lib.schemas.leads import Lead
from lib.schemas.messages import Message
from lib.time import now_iso

from apps.agents.lead_qualification.services.lead_context import curate_enrichment
from apps.agents.lead_qualification.tools import build_tools

# Regional inference profile (not the `global.*` default) — global profiles
# don't expose CountTokens, which Strands calls before every turn for
# context-window accounting. Haiku also fits SMS latency/cost better than
# Sonnet for short conversational turns.
MODEL_ID = "us.anthropic.claude-haiku-4-5-20251001-v1:0"

# Extended thinking keeps the model's planning out of the visible text block:
# reasoning goes to a `reasoningContent` block, the SMS goes to the `text` block
# (see _extract_reply_text). max_tokens must exceed the thinking budget.
THINKING_BUDGET_TOKENS = 1024
MAX_TOKENS = 2048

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


def _extract_reply_text(result) -> str:
    """Return the assistant's final SMS text, skipping reasoning/other blocks.

    With extended thinking enabled the final message content is
    [reasoningContent, text]; the reasoning block must never reach the lead, so
    we return the first block that actually carries a `text` key.
    """
    message = getattr(result, "message", None)
    if not message:
        return ""
    for block in message.get("content") or []:
        if isinstance(block, dict) and "text" in block:
            return block["text"]
    return ""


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
    parts.extend(_firmographic_lines(lead.enrichment_data))
    return "\n\nLead profile:\n  " + "\n  ".join(parts)


def _firmographic_lines(enrichment_data) -> list[str]:
    """Render the curated ZoomInfo firmographics as profile lines (skipped when
    enrichment is absent or failed)."""
    enrichment = curate_enrichment(enrichment_data)
    lines: list[str] = []

    company = enrichment.get("company") or {}
    if company:
        bits = []
        if company.get("name"):
            bits.append(company["name"])
        if company.get("employee_count"):
            bits.append(f"{company['employee_count']} employees")
        rev = company.get("revenue_thousands_usd")
        if rev:
            bits.append(f"~${rev / 1000:.0f}M revenue" if rev >= 1000 else f"~${rev}K revenue")
        if company.get("location"):
            bits.append(company["location"])
        if company.get("website"):
            bits.append(company["website"])
        lines.append("company: " + " · ".join(bits))

    contact = enrichment.get("contact") or {}
    if contact:
        bits = []
        if contact.get("job_title"):
            bits.append(contact["job_title"])
        level = contact.get("management_level")
        if level:
            bits.append("/".join(level) if isinstance(level, list) else str(level))
        if bits:
            lines.append("role: " + " · ".join(bits))

    return lines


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
            model=BedrockModel(
                model_id=MODEL_ID,
                max_tokens=MAX_TOKENS,
                additional_request_fields={
                    "reasoning_config": {
                        "type": "enabled",
                        "budget_tokens": THINKING_BUDGET_TOKENS,
                    }
                },
            ),
            system_prompt=system_prompt,
            name="LeadQualificationAgent",
            tools=build_tools(lead_id),
            messages=history,
        )
        result = agent(inbound_body or "(no body)")

        text = _extract_reply_text(result)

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
