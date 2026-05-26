project_name = "textus-lead-qual"
environment  = "prod"
aws_region   = "us-east-1"

# false: dev (in the same AWS account) manages aws_api_gateway_account.
# Change to true if prod deploys to a separate AWS account.
manage_api_gateway_account = false

# TODO: per-env overrides before applying:
# - If prod deploys to the SAME AWS account as dev, change project_name to
#   "textus-lead-qual-prod" — every resource name is prefixed by project_name
#   and will collide otherwise.
# - Set scheduling_page_url to the production HubSpot link.
# - Tune resource sizing on critical lambdas if needed (currently inline in
#   ingestion.tf / integration.tf — promote to variables when needed).
# project_name        = "textus-lead-qual-prod"
# scheduling_page_url = "..."
