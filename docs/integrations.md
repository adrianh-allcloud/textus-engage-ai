# External Integrations

Technical reference for the three external systems the agent integrates with,
derived from the code. Credentials live in AWS Secrets Manager
(`textus-lead-qual/api-keys`) — see [Secrets](#secrets) below. For where each
integration sits in the pipeline, see [system-architecture.md](system-architecture.md).

---

## HubSpot

Source of marketing-qualified leads (inbound) and target for qualification
write-backs (outbound). Auth: a **Private App** bearer token (`hubspot_api_key`)
— a Private App is used because it supports both webhook delivery and CRM writes
in one credential (see [decisions.md](decisions.md) §12).

### Inbound — MQL webhook

- Delivered to `POST /webhooks/hubspot`; re-published to EventBridge as
  detail-type `hubspot.mql.received`, source `textus.webhook`.
- **Signature:** `X-HubSpot-Signature-v3` — the app verifies base64
  HMAC-SHA256 over the raw request body (`src/apps/api/auth.py`).
- **Idempotency key:** HubSpot `vid` (`detail."vid" || objectId || id`).
- **Properties ingested** (`detail.properties.*.value`): `phone` (→ `lead_id`,
  E.164), `email`, `firstname`, `lastname`, `company`, `hs_analytics_source`
  (→ `lead_source`), the five UTMs (`utm_source/medium/campaign/content/term`),
  `lifecyclestage`, `hs_lead_status`. The raw `detail` is stored on the lead for
  reference. HubSpot `vid` is kept as `hubspot_vid`.

### Outbound — contact write-back

- `HubspotService.update_contact` (`src/apps/api/services/hubspot.py`):
  `PATCH {hubspot_base_url}/crm/v3/objects/contacts/{hubspot_vid}` with body
  `{"properties": {...}}`, `Authorization: Bearer <hubspot_api_key>`.
- Reached only via the API route `POST /crm/update-hubspot`, which the agent's
  `update_hubspot` tool calls (credential boundary — see decisions §8).
- Status handling: 200 ok; 404 → not-found; other 4xx → rejected; 5xx → server
  error.

---

## TextUs

The SMS platform: inbound messages + delivery callbacks (inbound) and outbound
sends. Auth: bearer token (`textus_api_key`); the account is addressed by
`textus_account_slug`.

### Inbound — SMS webhook & delivery callbacks

- Delivered to `POST /webhooks/textus`; re-published to EventBridge as
  detail-type `textus.sms.inbound`, source `textus.webhook`.
- **Signature:** `X-TextUs-Signature` — hex HMAC-SHA256 over the raw body.
- **Idempotency key:** `[detail.message.id, detail.message.status]` (each
  delivery-status transition processes once).
- **Fields used** (`ingest_sms`): `conversation.phoneNumber` (→ `lead_id`),
  `conversation.slug` (→ session), `message.id` (→ `textus_message_id`),
  `message.body`, `message.direction`, `message.status`,
  `message.displayTimestamp`, `assignedContact` name/id, `action`.
- **Direction normalization:** `in`/`incoming` → `inbound`,
  `out`/`outgoing` → `outbound` (TextUs sends `in`/`out` in practice; docs use
  the longer forms — both are handled).
- **Outbound delivery callbacks** arrive on the same webhook: they reconcile the
  status of the originating row in place (matched by `textus_message_id` via the
  `textus-message-id-index` GSI) rather than creating a new row, and do not
  re-trigger the agent.

### Outbound — send

- `dispatch_messages` (`src/apps/lambdas/dispatch_messages/handler.py`):
  `POST {textus_base_url}/{account_slug}/messages` with body
  `{"to": <lead_id>, "body": <text>, "channel": "sms"}`,
  `Authorization: Bearer <textus_api_key>`,
  `Accept: application/vnd.textus+jsonld`.
- On success the response `id` is stored as `textus_message_id` and the row's
  status is set from `deliveryState`; the row `timestamp` is rewritten to the
  actual send instant. 5xx / network errors raise so the (SQS-backed) invocation
  retries; non-retryable rejections set `REJECTED`.
- The agent never sends directly — all outbound goes through this dispatcher
  (decisions §5, §7).

---

## ZoomInfo

Lead enrichment, triggered by the `lead.created` event (`enrich_lead`). Auth is
**PKI**: the account is provisioned with `zoominfo_client_id` +
`zoominfo_private_key` (and `zoominfo_username`), not a password.

- **Authenticate (PKI):** self-sign a short-lived RS256 client JWT (claims
  `aud=enterprise_api`, `iss=api-client@zoominfo.com`, `username`, `client_id`,
  ~5-min expiry) and present it as `Authorization: Bearer <client_jwt>` to
  `POST {zoominfo_base_url}/authenticate` → `{"jwt": <access_token>}`. The access
  token (valid ~60 min) is cached ~55 min across warm invocations. A failed
  auth/enrich surfaces ZoomInfo's response body in the error (not just the status).
- **Contact enrich:** `POST /enrich/contact`
  `{"matchPersonInput":[{"emailAddress": <email>}], "outputFields":[...]}`.
- **Company enrich:** `POST /enrich/company`
  `{"matchCompanyInput":[{"companyId": <id>}], "outputFields":[...]}`, where
  `companyId` is **nested** under the contact record's `company.id` (no top-level
  field).
- **Output fields must exclude tier-disallowed fields** or ZoomInfo 400s the
  whole request: contact `linkedInUrl`; company `industry`, `subIndustry`,
  `founded`.
- **Response shape:** the matched record is nested at `data.result[0].data[0]`.
- Result is stored on the lead as `enrichment_data` — a **JSON string** (not a
  pynamodb `MapAttribute`, for backward-compat with existing raw-boto3 rows) —
  with `enrichment_status` (`completed` / `skipped_no_email` / `failed`).
  Enrichment is **non-blocking**: a lead with no email is skipped; auth/HTTP
  errors mark `failed` without halting qualification. The curated firmographics
  (company size, revenue — in **thousands of USD** — and location; contact
  title/seniority) are surfaced into the agent's prompt — see
  [decisions.md](decisions.md) §7.

---

## Secrets

All credentials are JSON fields in the Secrets Manager secret
`textus-lead-qual/api-keys` (KMS-encrypted), fetched at runtime via
`lib.secrets` / `apps.api.settings`:

| Key | Used by |
|-----|---------|
| `hubspot_api_key` | HubSpot CRM write-back (`/crm`) |
| `hubspot_webhook_secret` | HubSpot inbound HMAC verification |
| `textus_api_key` | TextUs send (`dispatch_messages`) |
| `textus_account_slug` | TextUs send (account path) |
| `textus_webhook_secret` | TextUs inbound HMAC verification |
| `agent_api_key` | Agent → API auth for `/crm` |
| `zoominfo_username` / `zoominfo_client_id` / `zoominfo_private_key` | ZoomInfo PKI enrichment |

Populate after the first deploy (see the README "Populate secrets" step);
Terraform ignores subsequent `secret_string` changes so applies don't clobber
real values.
