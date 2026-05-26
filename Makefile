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

.PHONY: help test plan apply destroy tail-logs scrape-docs strip-docs docs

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
	uv run python scripts/scrape_textus_docs.py

strip-docs: ## Strip images + Related Articles: docs/textus/raw/ → rag/
	uv run python scripts/strip_images_and_related.py

docs: scrape-docs strip-docs ## Full docs pipeline (scrape then strip)
