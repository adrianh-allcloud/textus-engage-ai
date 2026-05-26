variable "project_name" {
  description = "Project name used as prefix for all resources"
  type        = string
  default     = "textus-lead-qual"
}

variable "environment" {
  description = "Deployment environment (dev, prod)"
  type        = string
  default     = "dev"
}

variable "aws_region" {
  description = "AWS region to deploy into"
  type        = string
  default     = "us-east-1"
}

# Powertools Lambda layer is published per-region by AWS.
# Layer ARN format: arn:aws:lambda:{region}:017000801446:layer:AWSLambdaPowertoolsPythonV3-python312-x86_64:{version}
# Check the current version: https://docs.powertools.aws.dev/lambda/python/latest/#lambda-layer
variable "powertools_layer_version" {
  description = "Version number of the AWS Lambda Powertools Python V3 layer"
  type        = number
  default     = 7
}

variable "session_ttl_hours" {
  description = "TTL for session records in DynamoDB (hours)"
  type        = number
  default     = 24
}

variable "scheduling_page_url" {
  description = "HubSpot meetings scheduling link SMSed to qualified leads for human handoff. Stored in SSM Parameter Store so sales can change without a code deploy."
  type        = string
  default     = "https://meetings.hubspot.com/kevin-fredrick3/textus-bdr-demo"
}

###############################################################################
# AgentCore runtime variables
###############################################################################

variable "agent_name" {
  description = "Name for the AgentCore runtime (max 48 chars, alphanumeric and underscores, starts with a letter)"
  type        = string
  default     = "LeadQualificationAgent"

  validation {
    condition     = can(regex("^[a-zA-Z][a-zA-Z0-9_]{0,47}$", var.agent_name))
    error_message = "Agent name must start with a letter, max 48 characters, alphanumeric and underscores only."
  }
}

variable "network_mode" {
  description = "Network mode for AgentCore runtime"
  type        = string
  default     = "PUBLIC"

  validation {
    condition     = contains(["PUBLIC", "PRIVATE"], var.network_mode)
    error_message = "Network mode must be either PUBLIC or PRIVATE."
  }
}

variable "image_tag" {
  description = "Docker image tag for the AgentCore runtime container. When empty (default), the tag is derived from the agent source archive MD5 so every content change pushes a new immutable tag and Terraform updates the AgentCore runtime to a new version. Override with a specific tag (e.g. a release SHA) only when pinning to a known image."
  type        = string
  default     = ""
}

variable "agentcore_description" {
  description = "Description of the AgentCore runtime"
  type        = string
  default     = "Lead qualification agent runtime"
}

variable "agentcore_environment_variables" {
  description = "Extra environment variables passed to the AgentCore runtime container"
  type        = map(string)
  default     = {}
}

variable "ecr_repository_name" {
  description = "ECR repository name suffix"
  type        = string
  default     = "lead-qualification-agent"
}

variable "manage_api_gateway_account" {
  description = "Whether to manage the account-level aws_api_gateway_account resource. Set true for the env that owns it (one per AWS account)."
  type        = bool
  default     = false
}

###############################################################################
# Computed locals
###############################################################################

data "aws_caller_identity" "current" {}
data "aws_region" "current" {}

locals {
  account_id = data.aws_caller_identity.current.account_id
  region     = data.aws_region.current.region

  agentcore_prefix = "${var.project_name}-agentcore"
}
