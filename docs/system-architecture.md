# System Architecture

Colored Mermaid diagram of the TextUs Lead Qualification system, reconstructed from `terraform/` and `src/`.

```mermaid
%%{init: {'flowchart': {'curve': 'basis', 'nodeSpacing': 50, 'rankSpacing': 70}}}%%
flowchart LR
    %% =========================
    %% Lane 1 — External
    %% =========================
    subgraph L1[External]
        direction TB
        HubSpot[HubSpot]:::external
        TextUs[TextUs]:::external
        ZoomInfo[ZoomInfo]:::external
    end

    %% =========================
    %% Lane 2 — Ingress
    %% =========================
    subgraph L2[Ingress]
        direction TB
        APIGW[API Gateway<br/>/webhooks/*]:::api
        WebhookGW[webhook_gateway<br/>HMAC + PutEvents]:::lambda
        EB([EventBridge bus]):::event
    end

    %% =========================
    %% Lane 3 — Ingest
    %% =========================
    subgraph L3[Ingest]
        direction TB
        IngestMQL[ingest_mql]:::lambda
        IngestSMS[ingest_sms]:::lambda
        EnrichLead[enrich_lead]:::lambda
    end

    %% =========================
    %% Lane 4 — Data
    %% =========================
    subgraph L4[DynamoDB]
        direction TB
        LeadProfiles[(LeadProfiles)]:::data
        Messages[(Messages<br/>+ Stream)]:::data
        Sessions[(Sessions)]:::data
        DecisionLogs[(DecisionLogs)]:::data
        Idempotency[(Idempotency)]:::data
    end

    %% =========================
    %% Lane 5 — Dispatch + Agent
    %% =========================
    subgraph L5[Dispatch & Agent]
        direction TB
        Dispatch[dispatch_messages<br/>DDB stream consumer]:::lambda
        Worker[agent_worker<br/>async invoke]:::lambda
        Agent[AgentCore Runtime<br/>Strands agent<br/>tools: schedule_message,<br/>current_time, calculator]:::ai
        Scheduler[EventBridge Scheduler<br/>rate 1m]:::event
        Poller[scheduler_poller]:::lambda
    end

    %% =========================
    %% Side — Build pipeline
    %% =========================
    subgraph Build[Agent Image Build]
        direction LR
        S3Src[S3 source]:::infra --> CodeBuild[CodeBuild ARM64]:::infra --> ECR[ECR]:::infra
    end

    %% =========================
    %% Side — Shared infra
    %% =========================
    subgraph Shared[Shared Infra]
        direction TB
        Secrets[Secrets Manager]:::secret
        KMS[KMS CMK]:::secret
        SSM[SSM Param]:::secret
        DLQs[SQS DLQs x5]:::dlq
        KB[S3 KB bucket]:::infra
    end

    %% =========================
    %% Primary flow (solid)
    %% =========================
    HubSpot --> APIGW
    TextUs  --> APIGW
    APIGW --> WebhookGW --> EB

    EB --> IngestMQL
    EB --> IngestSMS
    EB --> EnrichLead

    IngestMQL --> LeadProfiles
    IngestSMS --> Messages
    IngestSMS --> Sessions
    EnrichLead --> ZoomInfo
    EnrichLead --> LeadProfiles

    Messages -.->|stream| Dispatch
    Dispatch -- outbound sending --> TextUs
    Dispatch -.->|inbound: async invoke| Worker
    Dispatch --> Messages
    Worker -- cancel pending + invoke --> Agent
    Worker -- cancel scheduled --> Messages

    Agent -- final text → status=sending<br/>schedule_message → status=scheduled --> Messages
    Agent -- read history --> Messages
    Agent -- read profile --> LeadProfiles

    Scheduler --> Poller --> Messages

    %% Build pipeline -> agent
    ECR -.->|container_uri| Agent

    %% Event re-publish
    IngestMQL -.->|lead.created| EB

    %% =========================
    %% Styles
    %% =========================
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

**Shared infra (not drawn as arrows to keep the diagram readable):**

| Resource | Used by |
|---|---|
| `Secrets Manager / api-keys` | `webhook_gateway`, `enrich_lead`, `dispatch_messages` |
| `SSM /scheduling-page-url` | available to agent for human-handoff link |
| `KMS data-key` | encrypts all DynamoDB tables, the Secrets Manager secret, and S3 KB bucket |
| `SQS DLQs` (`mql-dlq`, `sms-dlq`, `enrich-dlq`, `dispatch-dlq`, `agent-worker-dlq`) | async-failure destinations for the five async Lambdas |

## Color Legend

| Color | Layer | Components |
|-------|-------|------------|
| 🔴 Red | External | HubSpot, TextUs, ZoomInfo |
| 🟠 Light orange | API | API Gateway REST |
| 🟡 Yellow | Event bus / scheduler | EventBridge bus, EventBridge Scheduler |
| 🟢 Green | Lambdas | `webhook_gateway`, `ingest_*`, `enrich_lead`, `dispatch_messages`, `agent_worker`, `scheduler_poller` |
| 🟣 Purple | DynamoDB | LeadProfiles, Messages, Sessions, DecisionLogs, Idempotency |
| 🌸 Pink | AI runtime | Bedrock AgentCore Runtime |
| 🔵 Blue | Build / storage | S3 source bucket, CodeBuild, ECR, S3 KB |
| 🟧 Dark orange | Config / secrets | Secrets Manager, SSM, KMS |
| ⚫ Gray | DLQs | SQS dead-letter queues |

## End-to-End Flow

1. **Webhook in** — HubSpot / TextUs → API Gateway → `webhook_gateway` (HMAC verify, then `PutEvents` to the `lead_events` bus).
2. **Fan-out** — EventBridge rules route to `ingest_mql` (writes `LeadProfiles`, publishes `lead.created`), `ingest_sms` (writes inbound `Messages` + `Sessions`), and `enrich_lead` (ZoomInfo → `LeadProfiles`).
3. **DDB stream → Dispatcher** — every `Messages` insert/modify hits `dispatch_messages`:
   - `outbound + sending` → POST to TextUs, update status, chain `next_schedules`.
   - `inbound + received` → `lambda:Invoke(InvocationType=Event)` against `agent_worker` and return immediately, so the DDB stream isn't held hostage by Bedrock latency.
4. **Agent worker** — `agent_worker` runs asynchronously, **cancels any stale `scheduled` rows for the lead** (must happen before invoke so the agent's own `schedule_message` writes survive), then calls `bedrock-agentcore:InvokeAgentRuntime` synchronously. Async-invoke retries twice, then fails to `agent-worker-dlq`.
5. **Agent decides** — the Strands agent reads history from `Messages` (`lead-timestamp-index`) and the lead from `LeadProfiles`. Its **final text response IS the SMS reply**: after the run, the agent writes that text as a new `Messages` row with `status=sending`. Tools available:
   - `schedule_message` (custom) → writes a `status=scheduled` row at a future `timestamp` (follow-up nudge)
   - `current_time` (strands_tools prebuilt) → ISO-8601 UTC clock
   - `calculator` (strands_tools prebuilt) → SymPy-backed arithmetic for date deltas and any numeric work
6. **Scheduled sends** — `EventBridge Scheduler` (rate 1m) → `scheduler_poller` flips due `scheduled` rows to `sending`; the resulting stream event re-enters the dispatcher and goes out to TextUs.
7. **Agent image build** — Terraform zips the agent source → S3 → CodeBuild (ARM64) → ECR; AgentCore pulls the tagged image.
