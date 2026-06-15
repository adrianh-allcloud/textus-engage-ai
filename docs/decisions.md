# Architecture Decisions

Durable, current-state technical decisions behind the lead-qualification agent,
authored from the code and infrastructure. Where the implementation evolved from
the original POC plan, the **"Evolved from"** note records the change.

For the runtime picture see [system-architecture.md](system-architecture.md);
for integration specifics see [integrations.md](integrations.md).

---

## 1. Lead identity = E.164 phone number

`lead_id` is the lead's **E.164 phone** (`+13035551234`), used as the partition
key in every DynamoDB table.

**Why:** phone appears in both HubSpot MQL and TextUs SMS payloads in the same
format, so records stitch together with no cross-system lookup or GSI. A lead
without a phone can't receive SMS anyway, so "has phone" is already required.
HubSpot's contact id is kept as `hubspot_vid` for cross-reference/writeback.

**Consequence:** `ingest_mql` raises (→ DLQ) if an MQL payload has no phone.

## 2. Webhook HMAC verification at the edge app

Inbound webhooks are HMAC-verified by the FastAPI **`api`** app before anything
is published to EventBridge.

**Why:** HMAC validation needs the raw request **body**, which API Gateway
REQUEST authorizers cannot see. A proxy that receives the full request is
required. Verification (`src/apps/api/auth.py`): TextUs = hex HMAC-SHA256 over
the body (`X-TextUs-Signature`); HubSpot = base64 HMAC-SHA256 over the body
(`X-HubSpot-Signature-v3`). Invalid → HTTP 401 before any event is published.

**Evolved from:** a standalone `webhook_gateway` Lambda. The role is now part of
the `api` FastAPI app (which also hosts `/crm` and `/healthz`).

## 3. Webhook idempotency on business keys

Both ingest Lambdas use Lambda Powertools `@idempotent` with an
`event_key_jmespath` on a **business** identifier (not the EventBridge envelope,
which is unique per delivery and would defeat dedup).

- `ingest_mql`: `detail."vid" || detail."objectId" || detail."id"` (HubSpot id).
- `ingest_sms`: `[detail.message."id", detail.message.status]` — each
  delivery-status transition processes once; true retries dedup.

24h TTL on the `Idempotency` table covers both providers' retry windows
(HubSpot retries ~10× over ~10h; TextUs retries for 12h on a 504).

## 4. Async failure → SQS DLQs

Every asynchronously-invoked Lambda has an SQS dead-letter queue
(`*-dlq`). EventBridge→Lambda is async: after 2 retries AWS drops the event
unless a failure destination is set. For a webhook pipeline, silent loss is
unacceptable; DLQ messages carry the original payload + error for replay.

## 5. Stream-driven dispatch and agent invocation

The agent is driven off the **Messages DynamoDB Stream**, not a direct event.
`dispatch_messages` consumes the stream and routes by row state:

- `OUTBOUND + SENDING` → send via TextUs.
- `INBOUND + RECEIVED` → **async-invoke** `agent_worker` and return immediately,
  keeping the slow Bedrock call (~5–15s) off the stream-consumer path.

`agent_worker` calls the AgentCore runtime; the agent's reply is written back as
an `OUTBOUND + SENDING` row, which the stream then sends — closing the loop.

**Dispatcher specifics:** before sending, `dispatch_messages` refetches the row
to read its current typed state and skip if status already moved past `sending`
(idempotency); on a successful send it overwrites `timestamp` with the actual
send instant so the `lead-timestamp-index` timeline reflects when the recipient
saw the message; 5xx/unknown responses raise so the (SQS-backed) invocation
retries while non-retryable rejections set `REJECTED`. A stream record that
can't be isolated fails the whole batch so the event-source mapping can
bisect/retry/DLQ.

## 6. Context retrieval = DynamoDB direct, in-process

The agent reads lead context with direct DynamoDB Get/Query (profile by
`lead_id`, recent messages via `lead-timestamp-index`), assembled **in-process**
inside the agent runtime (`get_lead_context` tool / `LeadContextService`).

**Why:** access patterns are known and structured (no semantic search over
history needed at this scale); single-digit-ms reads, one consistency model, one
IAM surface. OpenSearch Serverless is reserved for the **knowledge base** only
(decision 9), not conversation history.

**Evolved from:** a dedicated `get_lead_context` **Lambda**. Context assembly now
runs in the agent process — no extra hop.

## 7. Agent framework = Strands on AgentCore Runtime, inline tools

The agent is a Strands `Agent` running on the Bedrock **AgentCore Runtime**
(containerized, built via CodeBuild → ECR). Model: Claude **Haiku 4.5** (regional
inference profile — global profiles don't expose the `CountTokens` Strands calls
each turn; Haiku fits SMS latency/cost).

- **Tools are defined inline** as Strands `@tool` functions
  (`tools.py`): `search_knowledge_base`, `get_lead_context`, `schedule_message`,
  `update_hubspot`, plus `current_time`/`calculator` from `strands_tools`.
- **Output contract:** the agent's final **text** IS the SMS. It never sends SMS
  directly — outbound is owned solely by `dispatch_messages`.
- **Extended thinking:** runs with `reasoning_config {enabled, budget_tokens:1024}`,
  `max_tokens:2048` (must exceed the thinking budget). Planning stays in a hidden
  `reasoningContent` block; the extractor takes the final `text` block
  (`_extract_reply_text`). This prevents the model's planning prose from leaking
  into customer replies.
- **Lead context in the prompt:** `_profile_blurb` injects name/email/status plus
  curated ZoomInfo firmographics (`curate_enrichment` — company size/revenue/
  location, contact title/seniority) so the agent qualifies with firmographic
  awareness. `revenue` is in thousands of USD (see [integrations.md](integrations.md)).
- **`agent_api_key` is cached in-process for 5 min** (AgentCore containers run for
  hours, so without it every tool call would hit Secrets Manager); the agent
  container uses boto3 directly since it lacks Powertools.
- **Tool errors are masked to the LLM:** the knowledge-base tool logs the real
  cause server-side but returns only a generic error — exceptions can carry
  request IDs / internal detail that must not reach the model (or the reply).

**Evolved from:** the planned **AgentCore Gateway** hosting three tool **Lambdas**
(`get_lead_context`, `update_hubspot`, `send_sms`) over MCP. The build instead
uses inline Strands tools; there is no Gateway, no MCP tool-Lambdas, and no
`send_sms` tool (dispatch owns sending).

## 8. HubSpot writes go through the API `/crm` boundary

The agent's `update_hubspot` tool calls the `api` route `POST /crm/update-hubspot`
rather than holding HubSpot credentials itself. The API performs
`PATCH /crm/v3/objects/contacts/{vid}`.

**Why:** keeps the HubSpot Private App token on the API service (one credential
boundary) and out of the agent runtime; the agent is authorized via `agent_api_key`.

## 9. Knowledge base: Bedrock KB + hierarchical chunking

Factual answers are grounded in a Bedrock Knowledge Base over OpenSearch
Serverless, embedding the TextUs help-center corpus (`docs/textus/rag/`) with
Titan Text Embeddings v2.

**Chunking — hierarchical** (sized to the measured corpus, max doc ~2,050 tokens):
parent `max_tokens` 4,096 (returned as context, not embedded), child `max_tokens`
512 (embedded/matched), `overlap` 100. A query matches a precise child but
Bedrock returns the enclosing parent (whole article). Retrieval replaces matched
children with their parent and de-duplicates, so distinct whole articles are
returned; keep `numberOfResults` small. Config lives in
`terraform/modules/knowledge_base/`. The agent answers **only** from retrieved
results, else defers to a human.

## 10. Opt-out = platform-enforced

TCPA opt-out is enforced by the TextUs platform (it rejects sends to opted-out
contacts); no pre-send API check. Avoids duplicating enforcement and adding
latency/cost to every send.

## 11. Human handoff = scheduling link via SMS

Handoff is a normal outbound SMS containing a scheduling-page URL (a runtime
config value), not a TextUs conversation assignment. The link is always
available, so there's no rep-availability/routing failure mode.

## 12. HubSpot auth = Private App

A HubSpot Private App provides both webhook delivery and
`crm.objects.contacts.write` in one scoped, rotatable credential. (Service Keys
can do CRM writes but cannot receive webhooks, so they don't cover ingestion.)

## 13. Infrastructure as Code = Terraform (modular)

All infrastructure is Terraform, organized into modules (`foundation`, `data`,
`api`, `compute`, `knowledge_base`, `agentcore_runtime`, `lambda_function`) with
root files wiring cross-module dependencies. The agent image rebuilds via
CodeBuild on `apply` when the agent source hash changes (new immutable ECR tag →
AgentCore runtime version bump).

Lambda source archives exclude `**/__pycache__/**` and `**/*.pyc` so
`source_code_hash` is deterministic — otherwise bytecode Python writes into the
source tree on import (e.g. when the test suite runs before `apply`) would change
the hash and trigger a spurious redeploy of every lambda. Glob support in
`archive_file` `excludes` requires the archive provider `>= 2.7`.
