###############################################################################
# Root module — instantiates the 4 stacks under one terraform state.
#
# Dependency direction: foundation → data → compute → api
# agentcore and dispatch/agent_worker stay at root (to avoid circular deps
# between api_url and agentcore, and agentcore_runtime_arn and compute).
###############################################################################

module "foundation" {
  source = "./modules/foundation"

  project_name             = var.project_name
  powertools_layer_version = var.powertools_layer_version
}

module "knowledge_base" {
  source = "./modules/knowledge_base"

  name                      = "${var.project_name}-kb"
  collection_name           = "${var.project_name}-kb"
  knowledge_base_bucket_arn = module.foundation.knowledge_base_bucket_arn
  kms_key_arn               = module.foundation.kms_key_arn
  region                    = var.aws_region
}

module "data" {
  source = "./modules/data"

  project_name        = var.project_name
  kms_key_arn         = module.foundation.kms_key_arn
  scheduling_page_url = var.scheduling_page_url
}

module "compute" {
  source = "./modules/compute"

  project_name             = var.project_name
  kms_key_arn              = module.foundation.kms_key_arn
  event_bus_name           = module.foundation.event_bus_name
  event_bus_arn            = module.foundation.event_bus_arn
  powertools_layer_arn     = module.foundation.powertools_layer_arn
  lead_profiles_table_name = module.data.lead_profiles_table_name
  lead_profiles_table_arn  = module.data.lead_profiles_table_arn
  messages_table_name      = module.data.messages_table_name
  messages_table_arn       = module.data.messages_table_arn
  messages_stream_arn      = module.data.messages_stream_arn
  sessions_table_name      = module.data.sessions_table_name
  sessions_table_arn       = module.data.sessions_table_arn
  decision_logs_table_name = module.data.decision_logs_table_name
  decision_logs_table_arn  = module.data.decision_logs_table_arn
  idempotency_table_name   = module.data.idempotency_table_name
  idempotency_table_arn    = module.data.idempotency_table_arn
  api_keys_secret_name     = module.data.api_keys_secret_name
  api_keys_secret_arn      = module.data.api_keys_secret_arn
  scheduling_url_ssm_name  = module.data.scheduling_url_ssm_name
}

module "api" {
  source = "./modules/api"

  project_name               = var.project_name
  kms_key_arn                = module.foundation.kms_key_arn
  event_bus_name             = module.foundation.event_bus_name
  event_bus_arn              = module.foundation.event_bus_arn
  api_keys_secret_name       = module.data.api_keys_secret_name
  api_keys_secret_arn        = module.data.api_keys_secret_arn
  lead_profiles_table_arn    = module.data.lead_profiles_table_arn
  lead_profiles_table_name   = module.data.lead_profiles_table_name
  messages_table_arn         = module.data.messages_table_arn
  messages_table_name        = module.data.messages_table_name
  sessions_table_arn         = module.data.sessions_table_arn
  sessions_table_name        = module.data.sessions_table_name
  decision_logs_table_arn    = module.data.decision_logs_table_arn
  decision_logs_table_name   = module.data.decision_logs_table_name
  powertools_layer_arn       = module.foundation.powertools_layer_arn
  shared_schemas_layer_arn   = module.compute.shared_schemas_layer_arn
  manage_api_gateway_account = var.manage_api_gateway_account
}
