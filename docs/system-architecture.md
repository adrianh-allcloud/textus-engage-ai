# System Architecture

Colored Mermaid diagram of the TextUs Lead Qualification system, reconstructed
from `terraform/` and `src/`. Current as of 2026-06.

```mermaid
%%{init: {'flowchart': {'curve': 'basis', 'nodeSpacing': 50, 'rankSpacing': 70}}}%%
flowchart LR
    %% Lane 1 — External
    subgraph L1[External]
        direction TB
        HubSpot[HubSpot]:::external
        TextUs[TextUs]:::external
        ZoomInfo[ZoomInfo]:::external
    end

    %% Lane 2 — Ingress
    subgraph L2[Ingress]
        direction TB
        APIGW[API Gateway<br/>/proxy+]:::api
        API[api · FastAPI/Mangum<br/>HMAC verify → PutEvents<br/>/webhooks/* · /crm · /healthz]:::lambda
        EB([EventBridge bus]):::event
    end

    %% Lane 3 — Ingest
    subgraph L3[Ingest]
        direction TB
        IngestMQL[ingest_mql]:::lambda
        IngestSMS[ingest_sms]:::lambda
        EnrichLead[enrich_lead]:::lambda
    end

    %% Lane 4 — Data
    subgraph L4[DynamoDB]
        direction TB
        LeadProfiles[(LeadProfiles)]:::data
        Messages[(Messages<br/>+ Stream)]:::data
        Sessions[(Sessions)]:::data
        DecisionLogs[(DecisionLogs)]:::data
        Idempotency[(Idempotency)]:::data
    end

    %% Lane 5 — Dispatch + Agent
    subgraph L5[Dispatch & Agent]
        direction TB
        Dispatch[dispatch_messages<br/>DDB stream consumer]:::lambda
        Worker[agent_worker<br/>async invoke]:::lambda
        Agent[AgentCore Runtime<br/>Strands · Haiku 4.5 · extended thinking<br/>tools: get_lead_context, search_knowledge_base,<br/>schedule_message, update_hubspot,<br/>current_time, calculator]:::ai
        Scheduler[EventBridge Scheduler<br/>rate 1m]:::event
        Poller[scheduler_poller]:::lambda
    end

    %% Side — Knowledge base + build + shared
    subgraph KB[Knowledge Base]
        direction TB
        BedrockKB[Bedrock KB<br/>+ OpenSearch Serverless]:::infra
    end
    subgraph Build[Agent Image Build]
        direction LR
        S3Src[S3 source]:::infra --> CodeBuild[CodeBuild ARM64]:::infra --> ECR[ECR]:::infra
    end
    subgraph Shared[Shared Infra]
        direction TB
        Secrets[Secrets Manager]:::secret
        KMS[KMS CMK]:::secret
        SSM[SSM Param]:::secret
        DLQs[SQS DLQs x5]:::dlq
    end

    %% Primary flow
    HubSpot --> APIGW
    TextUs  --> APIGW
    APIGW --> API --> EB

    EB --> IngestMQL
    EB --> IngestSMS
    EB --> EnrichLead

    IngestMQL --> LeadProfiles
    IngestMQL -.->|lead.created| EB
    IngestSMS --> Messages
    IngestSMS --> Sessions
    EnrichLead --> ZoomInfo
    EnrichLead --> LeadProfiles

    Messages -.->|stream| Dispatch
    Dispatch -- outbound sending --> TextUs
    Dispatch -.->|inbound: async invoke| Worker
    Dispatch --> Messages
    Worker -- cancel scheduled + invoke --> Agent
    Worker -- cancel scheduled --> Messages

    Agent -- final text → status=sending<br/>schedule_message → status=scheduled --> Messages
    Agent -- read history --> Messages
    Agent -- read profile --> LeadProfiles
    Agent -.->|search_knowledge_base| BedrockKB
    Agent -.->|update_hubspot via /crm| API
    API -- /crm write --> HubSpot

    Scheduler --> Poller --> Messages
    ECR -.->|container_uri| Agent

    %% Styles
    classDef external fill:#FF6B6B,stroke:#C92A2A,stroke-width:2px,color:#fff
    classDef api      fill:#FFB84D,stroke:#E8590C,stroke-width:2px,color:#000
    classDef event    fill:#FFD93D,stroke:#F59F00,stroke-width:2px,color:#000
    classDef lambda   fill:#6BCB77,stroke:#2F9E44,stroke-width:2px,color:#fff
    classDef data     fill:#9775FA,stroke:#5F3DC4,stroke-width:2px,color:#fff
    classDef ai       fill:#F783AC,stroke:#A61E4D,stroke-width:2px,color:#fff
    classDef infra    fill:#4D96FF,stroke:#1864AB,stroke-width:2px,color:#fff
    classDef secret   fill:#FF922B,stroke:#D9480F,stroke-width:2px,color:#fff
    classDef dlq      fill:#868E96,stroke:#212529,stroke-width:2px,color:#fff
```

> Note: an earlier revision of this diagram showed a separate `webhook_gateway`
> Lambda. That role is now served by the **`api`** FastAPI app (HMAC verify →
> EventBridge), which also hosts the `/crm` HubSpot-write boundary used by the
> agent's `update_hubspot` tool.

**Shared infra (not drawn as arrows to keep the diagram readable):**

| Resource | Used by |
|---|---|
| `Secrets Manager / api-keys` | `api`, `enrich_lead`, `dispatch_messages`, agent runtime |
| `SSM /scheduling-page-url` | available to agent for human-handoff link |
| `KMS data-key` | encrypts all DynamoDB tables, the secret, and S3 buckets |
| `SQS DLQs` (`mql-dlq`, `sms-dlq`, `enrich-dlq`, `dispatch-dlq`, `agent-worker-dlq`) | async-failure destinations |

## Color legend

| Color | Layer | Components |
|-------|-------|------------|
| 🔴 Red | External | HubSpot, TextUs, ZoomInfo |
| 🟠 Light orange | API Gateway | REST `/{proxy+}` |
| 🟡 Yellow | Event bus / scheduler | EventBridge bus, Scheduler |
| 🟢 Green | Lambdas | `api`, `ingest_*`, `enrich_lead`, `dispatch_messages`, `agent_worker`, `scheduler_poller` |
| 🟣 Purple | DynamoDB | LeadProfiles, Messages, Sessions, DecisionLogs, Idempotency |
| 🌸 Pink | AI runtime | Bedrock AgentCore (Strands + Haiku 4.5) |
| 🔵 Blue | Build / KB | S3 source, CodeBuild, ECR, Bedrock KB + AOSS |
| 🟧 Dark orange | Config / secrets | Secrets Manager, SSM, KMS |
| ⚫ Gray | DLQs | SQS dead-letter queues |

## End-to-end flow

1. **Webhook in** — HubSpot / TextUs → API Gateway `/{proxy+}` → the **`api`**
   FastAPI app verifies the HMAC (`X-HubSpot-Signature-v3` base64,
   `X-TextUs-Signature` hex) and `PutEvents` to the EventBridge bus
   (`hubspot.mql.received` / `textus.sms.inbound`, source `textus.webhook`).
2. **Fan-out** — EventBridge rules route to `ingest_mql` (writes `LeadProfiles`,
   publishes `lead.created`), `ingest_sms` (writes inbound `Messages` +
   `Sessions`; reconciles outbound delivery callbacks in place), and `enrich_lead`
   (on `lead.created` → ZoomInfo → `LeadProfiles`). Webhook dedup uses the
   `Idempotency` table (Powertools): MQL keyed on HubSpot id, SMS on
   `[message.id, status]`.
3. **DDB stream → dispatcher** — every `Messages` insert/modify hits
   `dispatch_messages`:
   - `outbound + sending` → POST to TextUs, update status.
   - `inbound + received` → `lambda:Invoke(Event)` against `agent_worker` and
     return immediately, so the stream isn't held hostage by Bedrock latency.
4. **Agent worker** — `agent_worker` runs asynchronously, cancels stale
   `scheduled` rows for the lead, then calls
   `bedrock-agentcore:InvokeAgentRuntime`. Retries twice → `agent-worker-dlq`.
5. **Agent decides** — the Strands agent (Claude Haiku 4.5) reads history from
   `Messages` (`lead-timestamp-index`) and the lead from `LeadProfiles`. It runs
   with **extended thinking** (`reasoning_config`, budget 1024) so planning stays
   in a hidden `reasoningContent` block; the **final text block IS the SMS reply**
   and is written as a new `Messages` row with `status=sending`. Tools:
   - `get_lead_context` — in-process profile + recent history.
   - `search_knowledge_base` — Bedrock KB retrieve; answer factual questions only
     from results, else defer to a human.
   - `schedule_message` — writes a `status=scheduled` row for a future nudge.
   - `update_hubspot` — calls the `api` `/crm/update-hubspot` route (HubSpot
     credential boundary).
   - `current_time`, `calculator` — `strands_tools` prebuilt (date math).
6. **Scheduled sends** — EventBridge Scheduler (rate 1m) → `scheduler_poller`
   flips due `scheduled` rows to `sending`; the stream event re-enters the
   dispatcher and goes to TextUs.
7. **Agent image build** — Terraform zips the agent source → S3 → CodeBuild
   (ARM64) → ECR; AgentCore pulls the tagged image. A source-archive MD5 change
   forces a new immutable tag and an AgentCore runtime version bump.

## Identity & data model

- **`lead_id` = E.164 phone** is canonical across HubSpot and TextUs (ADR-001);
  HubSpot's `vid` is kept as `hubspot_vid` for cross-reference.
- **Messages** (`lead_id` + `message_id`): GSIs `lead-timestamp-index`
  (lead_id+timestamp, ALL), `scheduled-send-index` (status+timestamp, KEYS_ONLY),
  `textus-message-id-index` (KEYS_ONLY); stream `NEW_AND_OLD_IMAGES`. `message_id`
  is an opaque UUID4 (distinct from `textus_message_id`); `timestamp` is
  **polymorphic** — received-time for inbound, planned-send for scheduled,
  actual-send for sent/delivered (the dispatcher overwrites it on a successful
  TextUs call).
- **LeadProfiles** (`lead_id`), **Sessions** (`session_id`, 24h TTL),
  **DecisionLogs**, **Idempotency** (`id`, TTL `expiration`).
- **Datetimes** are stored as `%Y-%m-%dT%H:%M:%S.%f+0000` strings; pynamodb
  requires the literal `+0000`. `lib.time.FlexibleUTCDateTimeAttribute` also reads
  ISO variants (`Z`, `+00:00`) so existing rows self-heal on update.

## API surface (`src/apps/api`)

One FastAPI app via API Gateway `/{proxy+}`: `POST /webhooks/textus`,
`POST /webhooks/hubspot`, `POST /crm/update-hubspot` (agent → HubSpot write),
`GET /healthz`. The earlier `/tools/*` routes were removed (the agent reads
context in-process and never sends SMS directly).

## See also

- [decisions.md](decisions.md) — architecture decisions (identity, idempotency, agent framework, KB chunking, …).
- [integrations.md](integrations.md) — HubSpot / TextUs / ZoomInfo technical reference + secrets.
- [dev-tooling.md](dev-tooling.md) — webhook simulators, chat-cli, KB pipeline.
