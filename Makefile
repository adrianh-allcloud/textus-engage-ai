# Deployment and dev tasks. Default env is dev; override with ENV=prod.
#
# First-time setup (or after switching envs / backend changes):
#   cd terraform && terraform init -reconfigure -backend-config=envs/$(ENV).backend.hcl
#
# Day-to-day:
#   make plan
#   make apply
#   make test
#   make tail-logs FN=textus-lead-qual-api
#   make plan ENV=prod
#
ENV         ?= dev
TF_DIR      := terraform
TF_VAR_FILE := envs/$(ENV).tfvars
TF          := terraform -chdir=$(TF_DIR)

# Load local dev config (.env is gitignored). Provides SIM_PHONE for webhook
# sims. Leading '-' ignores a missing file; command-line vars still override.
-include .env

.PHONY: help test plan apply destroy tail-logs scrape-docs strip-docs docs \
        sim-sms sim-mql chat

help: ## Show available targets
	@grep -hE '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

test: ## Run pytest suite
	uv run pytest

plan: ## terraform plan (ENV=dev|prod)
	$(TF) plan -var-file=$(TF_VAR_FILE) -lock-timeout=2m

apply: ## terraform apply (ENV=dev|prod) — interactive confirm
	$(TF) apply -var-file=$(TF_VAR_FILE) -lock-timeout=2m

destroy: ## terraform destroy (ENV=dev|prod) — interactive confirm
	$(TF) destroy -var-file=$(TF_VAR_FILE) -lock-timeout=2m

tail-logs: ## Tail CloudWatch logs for a lambda (FN=<function-name>)
	@if [ -z "$(FN)" ]; then echo "ERROR: FN= required (e.g. make tail-logs FN=textus-lead-qual-api)"; exit 2; fi
	aws logs tail /aws/lambda/$(FN) --follow --format short

scrape-docs: ## Scrape docs.textus.com → docs/textus/raw/
	uv run python tools/knowledge_base/scrape_textus_docs.py

strip-docs: ## Strip images + Related Articles: docs/textus/raw/ → rag/
	uv run python tools/knowledge_base/strip_images_and_related.py

docs: scrape-docs strip-docs ## Full docs pipeline (scrape then strip)

# --- Webhook simulation (against the live deployed API) -----------------------
# Signs + POSTs fixture-based webhook events via scripts/simulate_{sms,mql}.py.
# Put your number in .env once (gitignored), then send messages inline:
#   echo 'SIM_PHONE=+1XXXXXXXXXX' >> .env
#   make sim-sms "Hello there"         # or:  make sim-sms MSG="Hello there"
#   make sim-mql                       # create a HubSpot MQL lead profile
# Override the number per-call with PHONE=+1...
# NOTE: a live sim-sms makes the agent reply and dispatch a REAL text to PHONE.
# Strip any surrounding quotes that `include .env` keeps literally (e.g. SIM_PHONE="+1...").
PHONE ?= $(subst ',,$(subst ",,$(SIM_PHONE)))
# Positional message: `make sim-sms "Hello"` — strip the target names, keep the rest.
MSG     ?= $(filter-out sim-sms sim-mql,$(MAKECMDGOALS))
SIM_SMS := uv run python tools/webhook_sim/sim_sms.py --phone "$(PHONE)"
SIM_MQL := uv run python tools/webhook_sim/sim_mql.py --phone "$(PHONE)"

_require-phone:
	@if [ -z "$(PHONE)" ]; then \
		echo "ERROR: no phone number. Set SIM_PHONE in your env or pass PHONE=+1... (e.g. make sim-sms PHONE=+19282237633 MSG=\"Hi\")"; \
		exit 2; \
	fi

sim-sms: _require-phone ## Simulate inbound TextUs SMS (MSG="text", PHONE/SIM_PHONE=+1...)
	@$(SIM_SMS) $(if $(strip $(MSG)),--message "$(strip $(MSG))")

sim-mql: _require-phone ## Simulate HubSpot MQL webhook → create lead profile (PHONE/SIM_PHONE=+1...)
	@$(SIM_MQL)

chat: _require-phone ## Live CLI chat with the agent (PHONE/SIM_PHONE=+1...; extra flags via ARGS, e.g. ARGS=--fresh)
	@uv run python tools/chat-cli/chat.py --phone "$(PHONE)" $(ARGS)

# Swallow positional words (e.g. the "Hello" in `make sim-sms "Hello"`) so they
# aren't treated as their own targets. Only matches names with no explicit rule.
%:
	@:
