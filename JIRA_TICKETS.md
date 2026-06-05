# Jira Tickets — Lead Qualification

Drafts ready to file. Set the project key + assignee when creating in Jira.

---

## TICKET-1 — Agent internal reasoning leaks into customer SMS replies

- **Type:** Bug
- **Priority:** High (customer-facing)
- **Status:** ✅ Fixed & deployed (verified)
- **Component:** AgentCore runtime / lead-qualification agent

**Description**
Outbound SMS replies intermittently included the model's internal planning
before the actual message (e.g. "The knowledge base results are about… Let me
defer this to a human rep." prepended to the real reply).

**Root cause**
Haiku wrote a planning preamble and the reply in a single text block. The
response extractor forwarded `content[0].text` verbatim, so the reasoning was
sent to the lead. Intermittent.

**Resolution**
- Enabled Bedrock extended thinking (`reasoning_config`, `budget_tokens=1024`,
  `max_tokens=2048`) so planning goes to a hidden `reasoningContent` block.
- Hardened extraction (`_extract_reply_text`) to return the first `text` block,
  never reasoning content.
- Added `tests/test_agent_response.py`. Deployed (AgentCore runtime v10 → v11),
  verified with a live send.

**Refs:** `src/apps/agents/lead_qualification/agent.py`

---

## TICKET-2 — Add TextUs/HubSpot webhook simulators & reorganize dev tooling

- **Type:** Task / Chore
- **Priority:** Medium
- **Status:** ✅ Done
- **Component:** Dev tooling

**Description**
No repeatable way to exercise the deployed pipeline without a real inbound, and
`scripts/` mixed shell build scripts with Python tooling.

**Work done**
- Signed webhook simulators (`tools/webhook_sim/sim_sms.py`, `sim_mql.py`,
  shared `sim_common.py`); Makefile `sim-sms` / `sim-mql`; phone from `.env`.
- Reorganized: `scripts/` = shell/build only; Python tooling under
  `tools/{knowledge_base,webhook_sim}/` by domain.
- Later: added `tools/chat-cli/` (live agent chat over the Messages stream).

**Refs:** `tools/`, `docs/internal/dev-tooling.md`

---

## TICKET-3 — Lead enrichment failing: ZoomInfo auth HTTP 400

- **Type:** Bug
- **Priority:** High
- **Status:** 🔲 Open (discovered, not fixed)
- **Component:** enrich-lead Lambda

**Description**
`enrich-lead` fails on every MQL lead; lead profiles land with
`enrichment_status: failed`. CloudWatch:
`ValueError: ZoomInfo auth failed: HTTP 400` at `_get_jwt_token (handler.py:136)`.

**Suspected cause**
Invalid/expired ZoomInfo credentials in `textus-lead-qual/api-keys`.

**Acceptance criteria**
- [ ] Correct ZoomInfo auth/credentials; secret updated.
- [ ] A simulated MQL lead reaches `enrichment_status: enriched`.
- [ ] Clearer error/alarm on enrichment auth failure.

**Refs:** `/aws/lambda/textus-lead-qual-enrich-lead`

---

## TICKET-4 — TextUs inbound SMS webhooks not delivered since 2026-05-29

- **Type:** Bug / Investigation
- **Priority:** High
- **Status:** 🔲 Open (root cause is TextUs-side; not fixed)
- **Component:** TextUs integration / API Gateway

**Description**
"Sent an SMS, no reply, no DDB record." API Gateway access logs show the last
real `POST /v1/webhooks/textus` from TextUs was **2026-05-29 03:34 UTC**; nothing
since. The deployed pipeline is healthy (confirmed via simulation 2026-06-04) —
the break is upstream of AWS: TextUs is not delivering inbound-message webhooks to
`https://e66zq2om27.execute-api.us-east-1.amazonaws.com/v1/webhooks/textus`.

**Acceptance criteria**
- [ ] Verify the TextUs webhook subscription is enabled and points at the URL.
- [ ] Confirm the inbound-message event type is subscribed on the correct account/number.
- [ ] Check TextUs delivery logs for failed attempts.
- [ ] (Nice-to-have) CloudWatch alarm: no `ingest-sms` invocations in N hours.

**Refs:** API Gateway access log `/aws/apigateway/textus-lead-qual-api`
