variable "name" {
  description = "Base name for KB resources (e.g. textus-lead-qual-kb)"
  type        = string
}

variable "collection_name" {
  description = "AOSS collection name. Lowercase, 3-32 chars."
  type        = string

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,31}$", var.collection_name))
    error_message = "collection_name must be lowercase, 3-32 chars, start with a letter."
  }
}

variable "index_name" {
  description = "Vector index name inside the collection"
  type        = string
  default     = "bedrock-knowledge-base-index"
}

variable "knowledge_base_bucket_arn" {
  description = "ARN of the existing S3 bucket holding KB source docs"
  type        = string
}

variable "kms_key_arn" {
  description = "ARN of the KMS key encrypting the KB bucket"
  type        = string
}

variable "region" {
  description = "AWS region"
  type        = string
}

variable "create_index_script_path" {
  description = "Path to create_oss_index.py (defaults to the module copy)"
  type        = string
  default     = ""
}
