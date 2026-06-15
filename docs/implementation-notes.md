# Implementation Notes

Code-level rationale extracted from inline comments to keep the source terse.
This is the "why" behind non-obvious implementation choices; for higher-level
architecture decisions see [decisions.md](decisions.md), and for external API
specifics see [integrations.md](integrations.md).

---

## Idempotency keying (ingest lambdas)

Powertools `@idempotent` defaults to hashing the **entire** event, which for an
EventBridge-delivered event includes per-delivery envelope metadata — so every
"identical" retry hashes differently and dedup silently breaks. Both ingest
lambdas key on a **business** identifier via `event_key_jmespath`:

- `ingest_mql`: `detail."vid" || detail."objectId" || detail."id"` (HubSpot id).
- `ingest_sms`: `[detail.message."id", detail.message.status]` — each
  delivery-status transition (queued → sent → delivered) processes once, while
  genuine duplicate retries of the same `(id, status)` dedup.

TTL is 24h, covering both providers' retry windows (HubSpot retries ~10× over
~10h; TextUs retries webhooks for 12h on 504). See [decisions.md](decisions.md) §3.

## Message data model (`lib/schemas/messages.py`)

- **`timestamp` is polymorphic:** received-time for inbound, planned-send for
  scheduled, actual-send for sent/delivered. The dispatcher overwrites it with
  the real send instant on a successful TextUs call, so the `lead-timestamp-index`
  timeline reflects when the recipient actually saw the message.
- **`message_id`** is an opaque UUID4, distinct from `textus_message_id` (TextUs's
  external id).
- **GSIs:** `scheduled-send-index` (status+timestamp, KEYS_ONLY),
  `textus-message-id-index` (sparse — only rows with a `textus_message_id` set,
  KEYS_ONLY), `lead-timestamp-index` (ALL projection so the agent reads
  body/status directly without a follow-up get).

## Direction normalization (`ingest_sms`)

Real TextUs webhooks send `direction` as `in` / `out` (verified live 2026-04-24
via end-to-end round-trip). The API docs and older fixtures use
`incoming` / `outgoing`. Both forms normalize to `inbound` / `outbound` so the
agent sees one canonical value. See [integrations.md](integrations.md).

## Dispatcher (`dispatch_messages`)

- **Refetches the row** before sending to read the current typed state and to
  provide idempotency — if status has already moved past `sending`, it skips.
- **Overwrites `timestamp`** with the actual send instant (see message model
  above).
- **Per-record failure isolation:** if a failing stream record can't be
  isolated, the whole batch is failed so the event-source mapping can
  bisect/retry/DLQ.
- 5xx / unknown responses raise so the (SQS-backed) invocation retries;
  non-retryable rejections set `REJECTED`.

## Lead model (`lib/schemas/leads.py`)

`enrichment_data` is stored as a **JSON string**, not a `MapAttribute`, for
backward-compatibility with raw-boto3 rows already in DynamoDB (a `MapAttribute`
would break deserialization of rows that stored `json.dumps` output).

## Timestamps (`lib/time.py`)

The canonical DynamoDB datetime format is `%Y-%m-%dT%H:%M:%S.%f+0000`; pynamodb
requires the literal `+0000` (it matches it as a literal and does **not** attach
a tzinfo, so UTC is set manually). `normalize_iso` also accepts ISO variants
(`Z`, `+00:00`), and `FlexibleUTCDateTimeAttribute` reads both the strict and
ISO forms so existing rows self-heal on update.

## Agent runtime (`apps/agents/lead_qualification`)

- **Model id** uses a **regional** inference profile, not the `global.*` default:
  global profiles don't expose `CountTokens`, which Strands calls before every
  turn for context-window accounting. Claude Haiku 4.5 fits SMS latency/cost.
  See [decisions.md](decisions.md) §7.
- **Extended thinking:** planning stays in a hidden `reasoningContent` block and
  the SMS goes to the `text` block; `_extract_reply_text` returns the first
  block carrying a `text` key. `max_tokens` must exceed the thinking budget.
- **API-key cache (`tools.py`):** the `agent_api_key` is cached in-process for 5
  minutes — AgentCore containers run for hours, so without it every tool call
  would hit Secrets Manager. Uses boto3 directly because the AgentCore container
  lacks Powertools.
- **Knowledge-base tool errors** are logged server-side for root-cause analysis
  but never echoed back to the LLM — the exception can carry request IDs /
  internal detail that would otherwise land verbatim in the tool result.
- The Strands `@tool` function docstrings are the **tool descriptions sent to the
  model** — they are intentionally fuller than ordinary code comments.

## ZoomInfo enrichment (`enrich_lead`)

- **PKI auth:** the account is provisioned for PKI (`client_id` + `private_key`,
  no password). Auth self-signs a short-lived RS256 client JWT and exchanges it
  at `/authenticate` for the access token. See [integrations.md](integrations.md).
- **Output fields must exclude tier-disallowed fields** or ZoomInfo 400s the
  whole request: contact `linkedInUrl`; company `industry`, `subIndustry`,
  `founded`.
- **Response parsing:** the matched record is nested at
  `data.result[0].data[0]`; `companyId` is nested under the record's
  `company.id` (no top-level field).

## Lambda packaging (`terraform/modules/lambda_function`)

`archive_file` excludes `**/__pycache__/**` and `**/*.pyc` so `source_code_hash`
is deterministic regardless of bytecode Python writes into the source tree on
import (e.g. when the test suite runs) — otherwise every lambda shows a spurious
redeploy. Requires the archive provider `>= 2.7` (glob support in `excludes`).

## Dev tooling

See [dev-tooling.md](dev-tooling.md). Notably, `sim_mql` reads its request body
from `tools/webhook_sim/payloads/`, deliberately decoupled from the
`tests/events/` fixtures so customizing a sim run never alters test inputs.
