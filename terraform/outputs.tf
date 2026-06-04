###############################################################################
# Outputs — routed through module stacks
###############################################################################

output "api_url" {
  description = "API Gateway base URL for all API endpoints (webhooks + agent tools)"
  value       = module.api.api_url
}

output "hubspot_webhook_url" {
  description = "HubSpot webhook endpoint — register this URL in HubSpot app settings"
  value       = "${module.api.api_url}/webhooks/hubspot"
}

output "textus_webhook_url" {
  description = "TextUs webhook endpoint — register this URL in TextUs integration settings"
  value       = "${module.api.api_url}/webhooks/textus"
}

output "event_bus_name" {
  description = "EventBridge custom event bus name"
  value       = module.foundation.event_bus_name
}

output "secrets_manager_name" {
  description = "Secrets Manager secret name — populate with actual API credentials after apply"
  value       = module.data.api_keys_secret_name
}

output "secrets_manager_arn" {
  description = "Secrets Manager secret ARN"
  value       = module.data.api_keys_secret_arn
}

output "knowledge_base_bucket" {
  description = "S3 bucket for FAQ docs and knowledge base content"
  value       = module.foundation.knowledge_base_bucket
}

output "docs_bucket" {
  description = "S3 bucket for RAG source documents (Textus help-center markdown, etc.)"
  value       = module.foundation.docs_bucket
}

output "knowledge_base_id" {
  value = module.knowledge_base.knowledge_base_id
}

output "knowledge_base_data_source_id" {
  value = module.knowledge_base.data_source_id
}

output "dynamodb_tables" {
  description = "DynamoDB table names"
  value = {
    lead_profiles = module.data.lead_profiles_table_name
    messages      = module.data.messages_table_name
    sessions      = module.data.sessions_table_name
    decision_logs = module.data.decision_logs_table_name
  }
}

output "ssm_parameters" {
  description = "SSM Parameter Store entries"
  value = {
    scheduling_page_url = module.data.scheduling_url_ssm_name
  }
}

# --- AgentCore Runtime (proxied from root-level module.agentcore_runtime) ---
output "agentcore_runtime_id" { value = module.agentcore_runtime.runtime_id }
output "agentcore_runtime_arn" { value = module.agentcore_runtime.runtime_arn }
output "agentcore_runtime_version" { value = module.agentcore_runtime.runtime_version }
output "agentcore_ecr_repository_url" { value = module.agentcore_runtime.ecr_repository_url }
output "agentcore_ecr_repository_arn" { value = module.agentcore_runtime.ecr_repository_arn }
output "agentcore_execution_role_arn" { value = module.agentcore_runtime.execution_role_arn }
output "agentcore_codebuild_project_name" { value = module.agentcore_runtime.codebuild_project_name }
output "agentcore_codebuild_project_arn" { value = module.agentcore_runtime.codebuild_project_arn }
output "agentcore_source_bucket_name" { value = module.agentcore_runtime.source_bucket_name }
output "agentcore_source_bucket_arn" { value = module.agentcore_runtime.source_bucket_arn }
output "agentcore_source_object_key" { value = module.agentcore_runtime.source_object_key }
output "agentcore_source_code_md5" { value = data.archive_file.agent_source.output_md5 }
