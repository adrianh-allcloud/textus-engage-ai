variable "function_name" {
  description = "Full Lambda function name (caller is responsible for any project prefixing)"
  type        = string
}

variable "source_dir" {
  description = "Path to the directory containing the Lambda handler source"
  type        = string
}

variable "handler" {
  description = "Lambda handler entrypoint (module.function)"
  type        = string
  default     = "handler.handler"
}

variable "runtime" {
  description = "Lambda runtime"
  type        = string
  default     = "python3.12"
}

variable "timeout" {
  description = "Lambda timeout in seconds"
  type        = number
  default     = 30
}

variable "memory_size" {
  description = "Lambda memory in MB"
  type        = number
  default     = 256
}

variable "reserved_concurrent_executions" {
  description = "Reserved concurrency. null disables reservation."
  type        = number
  default     = null
}

variable "layers" {
  description = "Lambda layer ARNs"
  type        = list(string)
  default     = []
}

variable "environment_variables" {
  description = "Lambda environment variables"
  type        = map(string)
  default     = {}
}

variable "tracing_mode" {
  description = "X-Ray tracing mode (Active or PassThrough)"
  type        = string
  default     = "Active"
}

variable "inline_policy_json" {
  description = "Inline IAM policy (JSON string) for function-specific permissions; pass an empty policy document if none. Basic execution and X-Ray are attached automatically."
  type        = string
}

variable "log_retention_days" {
  description = "CloudWatch log retention in days"
  type        = number
  default     = 14
}

variable "archive_excludes" {
  description = "Glob patterns excluded from the source archive. The __pycache__/*.pyc excludes keep source_code_hash deterministic (bytecode in the source tree would otherwise trigger spurious redeploys)."
  type        = list(string)
  default     = ["requirements.txt", "**/__pycache__/**", "**/*.pyc"]
}

variable "tags" {
  description = "Tags applied to all resources (merged with provider default_tags)"
  type        = map(string)
  default     = {}
}
