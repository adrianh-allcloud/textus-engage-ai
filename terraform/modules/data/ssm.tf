# Non-secret runtime config — changeable without a code deploy.
resource "aws_ssm_parameter" "scheduling_url" {
  name        = "/${var.project_name}/scheduling-page-url"
  description = "HubSpot meetings scheduling link SMSed to qualified leads for human handoff"
  type        = "String"
  value       = var.scheduling_page_url
  tier        = "Standard"
}
