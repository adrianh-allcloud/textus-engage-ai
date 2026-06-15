# Developer Tooling

Local tools for exercising the **deployed** pipeline without a real phone or the
HubSpot/TextUs consoles. All live under `tools/`, grouped by domain:

```
tools/
├── webhook_sim/                  # fire signed webhooks at the live API
│   ├── sim_common.py
│   ├── sim_sms.py
│   ├── sim_mql.py
│   └── payloads/                 # sim-owned request bodies (edit freely; not test inputs)
│       └── hubspot_mql.json
├── chat-cli/                     # live REPL chat with the deployed agent
│   ├── chat.py
│   └── stream_reader.py
└── knowledge_base/               # build the RAG corpus
    ├── scrape_textus_docs.py
    ├── strip_images_and_related.py
    └── ingest_kb.py
```

> ⚠️ These hit the **live deployed API** (AWS account `448016109566`, `us-east-1`).
> A simulated inbound SMS flows all the way through the agent, and
> `dispatch_messages` sends a **real outbound SMS** to the target phone. Use a
> number you control.

## Prerequisites

- `uv` (project env) and AWS credentials for the deployed account. Verify:
  `aws sts get-caller-identity` → `"Account": "448016109566"`.
- A phone you control, in `.env` (gitignored) at the repo root:
  ```
  SIM_PHONE=+1XXXXXXXXXX
  ```
  The Makefile loads `.env` and strips surrounding quotes; `PHONE=+1...` on the
  command line overrides it.
- Signing secrets are fetched from Secrets Manager (`textus-lead-qual/api-keys`)
  automatically — nothing to copy locally.

## Webhook simulators

Sign payloads exactly how the API verifies them
(`tools/webhook_sim/sim_common.py` mirrors `src/apps/api/auth.py`):

| Source | Signature | Payload |
|--------|-----------|---------|
| TextUs | `X-TextUs-Signature` = hex HMAC-SHA256 | `tests/events/textus_sms_inbound.json` |
| HubSpot | `X-HubSpot-Signature-v3` = base64 HMAC-SHA256 | `tools/webhook_sim/payloads/hubspot_mql.json` |

The HubSpot MQL body is a **sim-owned payload** (`tools/webhook_sim/payloads/`),
deliberately separate from the `tests/events/` fixtures — edit it freely (e.g. a
real email so ZoomInfo enrichment matches) without affecting the unit tests. The
phone is always overridden by `--phone` / `SIM_PHONE`.

Idempotency keys are randomized per run (TextUs `message.id`, HubSpot `vid`) so
repeated runs are each processed rather than deduped.

```bash
make sim-sms "Hi, interested in TextUs for our sales team"   # inbound SMS → agent replies (real SMS back)
make sim-sms MSG="Hello"                                     # explicit form
make sim-mql                                                 # HubSpot MQL → creates a lead profile
```

Direct invocation exposes more flags, including `--dry-run` (signs + prints, sends nothing):

```bash
uv run python tools/webhook_sim/sim_sms.py --phone +1XXXXXXXXXX --message "..." [--dry-run]
uv run python tools/webhook_sim/sim_mql.py --phone +1XXXXXXXXXX [--dry-run]
```

Verify it flowed through:

```bash
make tail-logs FN=textus-lead-qual-ingest-sms
aws dynamodb query --table-name textus-lead-qual-messages \
  --key-condition-expression "lead_id = :l" \
  --expression-attribute-values '{":l":{"S":"+1XXXXXXXXXX"}}' \
  --query "Items[].{ts:timestamp.S,dir:direction.S,body:body.S}" --output table
```

## chat-cli — live conversation with the agent

A turn-based REPL: you type → it fires a signed TextUs inbound webhook (reusing
the simulator) → the deployed agent replies → the reply is captured **off the
Messages DynamoDB Stream** and rendered as a chat bubble.

```mermaid
flowchart LR
    You[you type] --> Send[sign + POST<br/>/webhooks/textus]
    Send --> Pipe[ingest → stream → dispatch<br/>→ agent_worker → AgentCore]
    Pipe --> Row[(Messages:<br/>outbound reply row)]
    Row -.->|DDB stream| Reader[MessageStreamReader<br/>LATEST iterators, bg thread]
    Reader --> Bubble[render 🤖 bubble]
    Send -.->|real SMS| Phone[(your phone)]
```

```bash
make chat                       # uses SIM_PHONE from .env
make chat ARGS=--fresh          # purge this phone's history first, then chat
uv run python tools/chat-cli/chat.py --phone +1XXXXXXXXXX [--fresh] [--history N] [--region ...] [--table ...]
```

**Behavior**

- **Continue by default:** on launch it renders the last ~10 messages for the
  phone (history is keyed by `lead_id`, so conversations persist across runs).
- **`--fresh` / `/fresh`:** confirms, then deletes the phone's `Messages` rows
  (+ the `Sessions` row) so the agent starts cold.
- **UI:** your messages are right-aligned cyan bubbles; the agent's are
  left-aligned magenta bubbles with a `· HH:MM` timestamp. Multi-line replies
  stay grouped inside one bubble. The typed input line is cleared and replaced by
  your bubble after you press enter.
- **Commands:** `/help` · `/fresh` · `/history [N]` · `/quit` (`/q`, `/exit`).
  Anything else is a chat turn.

**Internals** (`tools/chat-cli/stream_reader.py`): `MessageStreamReader` reads the
`messages` stream with `LATEST` shard iterators in a background thread, filtering
to outbound rows for the chat phone (`_parse_outbound`). Each turn the REPL shows
an "agent is thinking…" spinner and waits on a queue (90s timeout → "still
processing", keeps listening).

**Caveats** — real SMS per turn (accepted); requires the correct AWS account;
known dev-tool limits: the background reader can stop silently on a
non-`ExpiredIterator` boto error (degrades to the reply timeout); stream/history/
purge queries don't paginate; the input-echo clear estimates width by char count.

## Knowledge-base content pipeline

Builds the RAG corpus the agent's `search_knowledge_base` tool retrieves from:

```bash
make scrape-docs    # tools/knowledge_base/scrape_textus_docs.py → docs/textus/raw/
make strip-docs     # tools/knowledge_base/strip_images_and_related.py → docs/textus/rag/
make docs           # both
uv run python tools/knowledge_base/ingest_kb.py --docs-dir docs/textus/rag   # ingest into the Bedrock KB
```

## Testing the tools

```bash
uv run python -m pytest tests/test_chat_stream.py tests/test_webhook_sim.py -v
```

Covers `_parse_outbound`, `MessageStreamReader._poll_once`, `parse_command`,
`build_textus_body`, and quiet `send_webhook`. Run the full suite with
`uv run python -m pytest`.

> Tip: use `uv run python -m pytest` (a bare `uv sync` prunes non-default
> dependency groups and breaks unrelated tests; `uv sync --all-groups` restores
> them).

See [system-architecture.md](system-architecture.md) for how these flows map onto
the deployed pipeline.
