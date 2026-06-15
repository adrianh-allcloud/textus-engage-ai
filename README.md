# TextUs Lead Qualification Agent

Conversational SMS AI agent that engages marketing-qualified leads (MQLs) from
HubSpot and qualifies them via SMS conversations on the TextUs platform. Inbound
webhooks are verified and fanned out through EventBridge; the agent runs on
Bedrock AgentCore and is driven off a DynamoDB stream.

## Architecture

```mermaid
flowchart LR
    HubSpot[HubSpot MQL] --> API
    TextUs[TextUs SMS] --> API[API · FastAPI/Mangum<br/>/webhooks/* · HMAC]
    API --> EB([EventBridge])
    EB --> IngestMQL[ingest_mql] --> LeadProfiles[(LeadProfiles)]
    IngestMQL -.->|lead.created| Enrich[enrich_lead] --> ZoomInfo[ZoomInfo]
    EB --> IngestSMS[ingest_sms] --> Messages[(Messages<br/>+ Stream)]
    Messages -.->|stream| Dispatch[dispatch_messages]
    Dispatch -->|outbound| TextUsSend[TextUs send]
    Dispatch -.->|inbound| Worker[agent_worker] --> Agent[AgentCore<br/>Strands · Haiku 4.5]
    Agent -->|reply row| Messages
```

The canonical identity for a lead is its **E.164 phone number** (`lead_id`),
shared across HubSpot and TextUs. Full current-state detail:
**[docs/system-architecture.md](docs/system-architecture.md)**.

## Repository structure

```
textus-lead-qualification/
├── src/
│   ├── apps/
│   │   ├── api/                     # FastAPI app (webhooks + /crm + /healthz), run on Lambda via Mangum
│   │   ├── agents/lead_qualification/  # AgentCore entrypoint (agent.py), tools.py, in-process services
│   │   └── lambdas/                 # ingest_mql, ingest_sms, enrich_lead, dispatch_messages,
│   │   │                            #   agent_worker, scheduler_poller
│   └── lib/                         # shared: schemas (pynamodb), events, secrets, time, enums
├── tools/                           # developer tooling (see docs/dev-tooling.md)
│   ├── webhook_sim/                 # sim_sms / sim_mql — fire signed webhooks at the live API
│   ├── chat-cli/                    # live REPL chat with the deployed agent (DDB-stream capture)
│   └── knowledge_base/              # scrape / strip / ingest the RAG corpus
├── scripts/                         # shell build scripts (Terraform-pinned): build-{api-layer,shared-layer,image}.sh
├── terraform/                       # module-based IaC (foundation, data, api, compute,
│   │                                #   knowledge_base, agentcore_runtime, lambda_function)
├── tests/                           # pytest suite + tests/events/ fixtures
├── docs/                            # internal docs (architecture, ADRs, dev tooling), customer docs
└── Makefile                         # deploy + dev tasks
```

## Prerequisites

- **uv** — Python 3.12 env/runner (`uv sync --all-groups` to install all groups).
- **Terraform** `>= 1.6` and **AWS credentials** for the target account
  (`us-east-1`; the deployed stack lives in account `448016109566`).
- Docker is **not** required locally — the AgentCore image builds via CodeBuild.

## Deployment

Uses the Makefile (wraps Terraform; `ENV=dev|prod`):

```bash
make plan                 # terraform plan
make apply                # terraform apply (also rebuilds the agent image when agent code changes)
make tail-logs FN=textus-lead-qual-ingest-sms
```

First-time / backend setup:

```bash
cd terraform && terraform init -reconfigure -backend-config=envs/dev.backend.hcl
```

### Populate secrets

After the first apply, the `textus-lead-qual/api-keys` secret holds placeholders.
Populate real credentials (Terraform ignores subsequent `secret_string` changes):

```bash
aws secretsmanager put-secret-value --secret-id textus-lead-qual/api-keys --secret-string '{
  "hubspot_api_key": "...",
  "hubspot_webhook_secret": "...",
  "textus_api_key": "...",
  "textus_account_slug": "...",
  "textus_webhook_secret": "...",
  "agent_api_key": "...",
  "zoominfo_username": "...",
  "zoominfo_password": "..."
}'
```

### Register webhooks

From `terraform output`:
- **HubSpot** → `hubspot_webhook_url`
- **TextUs** → `textus_webhook_url` (enable inbound message + delivery events)

The deployed endpoint is the single `/{proxy+}` REST API; webhook paths are
`/webhooks/hubspot` and `/webhooks/textus`.

## Development

```bash
make test                              # uv run pytest (full suite)
uv run python -m pytest -q             # equivalent; use `python -m pytest`, not bare pytest
```

Exercise the live pipeline locally (simulated webhooks, live agent chat) — see
**[docs/dev-tooling.md](docs/dev-tooling.md)**:

```bash
echo 'SIM_PHONE=+1XXXXXXXXXX' >> .env   # a number you control (gitignored)
make sim-sms "Hi, interested in TextUs"  # simulate an inbound SMS (sends a REAL reply SMS)
make sim-mql                             # simulate a HubSpot MQL → lead profile
make chat                                # live conversation with the agent
```

## Documentation

- [docs/system-architecture.md](docs/system-architecture.md) — current end-to-end architecture (Mermaid)
- [docs/decisions.md](docs/decisions.md) — architecture decisions (identity, idempotency, agent framework, KB chunking, …)
- [docs/integrations.md](docs/integrations.md) — HubSpot / TextUs / ZoomInfo technical reference + secrets
- [docs/implementation-notes.md](docs/implementation-notes.md) — code-level rationale (idempotency keying, data-model nuances, agent/enrich internals)
- [docs/dev-tooling.md](docs/dev-tooling.md) — webhook simulators, chat-cli, KB pipeline
