variable "name_prefix" {
  description = "Prefix applied to all AgentCore-related resource names (e.g. textus-lead-qual-agentcore)"
  type        = string
}

variable "agent_name" {
  description = "AgentCore runtime name. Max 48 chars, must start with a letter, alphanumeric + underscores only."
  type        = string

  validation {
    condition     = can(regex("^[a-zA-Z][a-zA-Z0-9_]{0,47}$", var.agent_name))
    error_message = "agent_name must start with a letter, max 48 chars, alphanumeric and underscores only."
  }
}

variable "agent_description" {
  description = "AgentCore runtime description"
  type        = string
  default     = ""
}

variable "image_tag" {
  description = "Docker image tag the runtime points at"
  type        = string
  default     = "latest"
}

variable "network_mode" {
  description = "AgentCore network mode"
  type        = string
  default     = "PUBLIC"

  validation {
    condition     = contains(["PUBLIC", "PRIVATE"], var.network_mode)
    error_message = "network_mode must be PUBLIC or PRIVATE."
  }
}

variable "environment_variables" {
  description = "Extra env vars passed to the runtime container. AWS_REGION/AWS_DEFAULT_REGION are added automatically."
  type        = map(string)
  default     = {}
}

variable "ecr_repository_name" {
  description = "ECR repo name suffix. Full name is <name_prefix>-<this>."
  type        = string
}

variable "source_archive_path" {
  description = "Local filesystem path to the zipped build context produced by the caller"
  type        = string
}

variable "source_archive_md5" {
  description = "MD5 of the zipped build context (used for S3 object key + null_resource trigger)"
  type        = string
}

variable "build_image_script_path" {
  description = "Path to scripts/build-image.sh on the local machine (passed to null_resource local-exec)"
  type        = string

  validation {
    condition     = length(var.build_image_script_path) > 0
    error_message = "build_image_script_path must be non-empty."
  }
}

variable "region" {
  description = "AWS region (used for log group ARNs in IAM policy and runtime env)"
  type        = string
}

variable "account_id" {
  description = "AWS account ID (used for IAM policy ARN constraints)"
  type        = string
}

variable "tags" {
  description = "Tags applied to all resources"
  type        = map(string)
  default     = {}
}

variable "ecr_image_retention_count" {
  description = "Number of most-recent images to retain in ECR (tagged or untagged)"
  type        = number
  default     = 5

  validation {
    condition     = var.ecr_image_retention_count >= 1
    error_message = "ecr_image_retention_count must be >= 1."
  }
}
