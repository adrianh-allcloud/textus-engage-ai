project_name = "textus-lead-qual"
environment  = "dev"
aws_region   = "us-east-1"

# Dev owns the account-level aws_api_gateway_account singleton.
# If prod is ever deployed to a separate AWS account, set this true there too.
manage_api_gateway_account = true
