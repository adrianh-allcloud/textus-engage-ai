###############################################################################
# Secrets Manager
###############################################################################

resource "aws_secretsmanager_secret" "api_keys" {
  name        = "${var.project_name}/api-keys"
  description = "API credentials for HubSpot, ZoomInfo, and TextUs integrations"
  kms_key_id  = var.kms_key_arn
}

resource "aws_secretsmanager_secret_version" "api_keys_initial" {
  secret_id = aws_secretsmanager_secret.api_keys.id

  secret_string = jsonencode({
    hubspot_api_key        = "PLACEHOLDER"
    hubspot_webhook_secret = "PLACEHOLDER"
    zoominfo_username      = "PLACEHOLDER"
    zoominfo_password      = "PLACEHOLDER"
    textus_api_key         = "PLACEHOLDER"
    textus_webhook_secret  = "PLACEHOLDER"
    agent_api_key          = "PLACEHOLDER"
  })

  lifecycle {
    ignore_changes = [secret_string]
  }
}
