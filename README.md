# TextUs Lead Qualification Agent

Conversational SMS AI agent that engages marketing-qualified leads (MQLs) from HubSpot and qualifies them to sales-qualified lead (SQL) or sales-accepted lead (SAL) status via SMS conversations on the TextUs platform.

## Architecture

```
HubSpot MQL webhook
      │
      ▼
API Gateway ──► Lambda Authorizer (HMAC) ──► EventBridge
                                                │
                                                ├──► ingest_mql Lambda ──► DynamoDB LeadProfiles
                                                │       │
                                                │       └─ publishes lead.created event
                                                │                │
                                                │                ▼
                                                │         enrich_lead Lambda ──► ZoomInfo API ──► DynamoDB
                                                │
                                                └──► ingest_sms Lambda ──► DynamoDB Messages/Sessions

Agent (Bedrock/AgentCore/Strands)
  └─ Tools defined inline in src/apps/agents/lead_qualification/tools.py
     (send_message, schedule_message — both write directly to DynamoDB)
```

## Repository Structure

```
textus-lead-qualification/
├── terraform/                      # Infrastructure as Code (Terraform)
│   ├── versions.tf                 # Terraform + provider version pins
│   ├── variables.tf                # project_name, environment, region
│   ├── foundation.tf               # KMS, S3, EventBridge bus
│   ├── dynamodb.tf                 # 5 DynamoDB tables with GSIs/TTL/PITR
│   ├── secrets.tf                  # Secrets Manager with placeholder values
│   ├── lambda_packaging.tf         # archive_file data sources for 7 Lambdas
│   ├── iam.tf                      # Lambda execution roles + scoped policies
│   ├── ingestion.tf                # Ingest Lambdas, EventBridge rules, DLQs
│   ├── api_gateway.tf              # REST API with direct EventBridge integration
│   ├── integration.tf              # Tool Lambdas (enrich, context, writeback, sms)
│   └── outputs.tf                  # API URL, event bus, secret ARN, Lambda ARNs
├── src/apps/lambdas/               # Python Lambda handler code, grouped by domain
│   ├── ingest/                     # webhook_gateway, ingest_mql, ingest_sms
│   ├── messaging/                  # dispatch_messages, scheduler_poller, agent_worker
│   └── enrichment/                 # enrich_lead
├── tests/                          # Unit tests + sample event payloads
├── docs/                           # Customer prerequisites, ADRs, etc.
└── jira_stories_data_engineer.csv  # Sprint backlog
```

## Prerequisites

- **Terraform** `>= 1.6.0`
- **AWS credentials** configured for the target account (via `aws configure` or SSO)
- **Python 3.12** for local Lambda development
- **Lambda Powertools layer** published in your target region (referenced via ARN; adjust `powertools_layer_version` variable if needed)

## Deployment

### 1. Initialize Terraform

```bash
cd terraform
terraform init
```

### 2. Review the plan

```bash
terraform plan
```

This should show ~50 resources to be created across 5 DynamoDB tables, 7 Lambda functions, 1 REST API, 3 EventBridge rules, and supporting IAM/KMS/S3 resources.

### 3. Apply

```bash
terraform apply
```

### 4. Populate Secrets Manager

After apply, the `textus-lead-qual/api-keys` secret is created with PLACEHOLDER values. Populate with real credentials:

```bash
aws secretsmanager put-secret-value \
  --secret-id textus-lead-qual/api-keys \
  --secret-string '{
    "hubspot_api_key": "...",
    "hubspot_webhook_secret": "...",
    "zoominfo_username": "...",
    "zoominfo_password": "...",
    "textus_api_key": "...",
    "textus_webhook_secret": "..."
  }'
```

Terraform's `lifecycle { ignore_changes = [secret_string] }` ensures subsequent `terraform apply` runs won't overwrite these values.

### 5. Register webhooks

Use the outputs from `terraform output`:

- **HubSpot**: Register `hubspot_webhook_url` in HubSpot app settings
- **TextUs**: Register `textus_webhook_url` in TextUs Settings → Integrations → Add Webhook. Events to enable: `message.received`, `message.delivered`, `message.failed`, `contact.opted_out`, `contact.opted_in`

### 6. Updating Lambda code

When you modify handler code in `lambdas/`, redeploy with:

```bash
terraform apply
```

The `archive_file` data sources re-zip each Lambda directory on every plan, and `source_code_hash` triggers Lambda function updates only when the code actually changes.

## State Management

This configuration uses **local state** (`terraform.tfstate` in the `terraform/` directory, gitignored) for POC simplicity. To migrate to remote S3 backend for production, add a `backend "s3"` block to `versions.tf` and run `terraform init -migrate-state`.

## Customer Documentation

See [docs/customer-prerequisites-and-decisions.md](docs/customer-prerequisites-and-decisions.md) for the full list of items needed from TextUs before kickoff, plus API reference summaries for TextUs, HubSpot, and ZoomInfo.
