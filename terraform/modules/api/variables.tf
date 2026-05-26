variable "project_name"             { type = string }
variable "kms_key_arn"              { type = string }
variable "event_bus_name"           { type = string }
variable "event_bus_arn"            { type = string }
variable "api_keys_secret_name"     { type = string }
variable "api_keys_secret_arn"      { type = string }
variable "lead_profiles_table_arn"  { type = string }
variable "lead_profiles_table_name" { type = string }
variable "messages_table_arn"       { type = string }
variable "messages_table_name"      { type = string }
variable "sessions_table_arn"       { type = string }
variable "sessions_table_name"      { type = string }
variable "decision_logs_table_arn"  { type = string }
variable "decision_logs_table_name" { type = string }
variable "powertools_layer_arn"     { type = string }
variable "shared_schemas_layer_arn" { type = string }

variable "manage_api_gateway_account" {
  type    = bool
  default = false
}
