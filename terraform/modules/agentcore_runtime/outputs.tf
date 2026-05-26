output "runtime_id" {
  description = "AgentCore runtime ID"
  value       = aws_bedrockagentcore_agent_runtime.this.agent_runtime_id
}

output "runtime_arn" {
  description = "AgentCore runtime ARN"
  value       = aws_bedrockagentcore_agent_runtime.this.agent_runtime_arn
}

output "runtime_version" {
  description = "AgentCore runtime version"
  value       = aws_bedrockagentcore_agent_runtime.this.agent_runtime_version
}

output "ecr_repository_url" {
  description = "ECR repository URL"
  value       = aws_ecr_repository.agent.repository_url
}

output "ecr_repository_arn" {
  description = "ECR repository ARN"
  value       = aws_ecr_repository.agent.arn
}

output "execution_role_arn" {
  description = "Agent execution IAM role ARN"
  value       = aws_iam_role.agent_execution.arn
}

output "execution_role_name" {
  description = "Agent execution IAM role name — attach additional aws_iam_role_policy resources to grant app-specific permissions (DDB, KMS, etc.) from outside the module."
  value       = aws_iam_role.agent_execution.name
}

output "codebuild_project_name" {
  description = "CodeBuild project name"
  value       = aws_codebuild_project.agent_image.name
}

output "codebuild_project_arn" {
  description = "CodeBuild project ARN"
  value       = aws_codebuild_project.agent_image.arn
}

output "source_bucket_name" {
  description = "S3 bucket for the agent source bundle"
  value       = aws_s3_bucket.agent_source.id
}

output "source_bucket_arn" {
  description = "S3 bucket ARN for the agent source bundle"
  value       = aws_s3_bucket.agent_source.arn
}

output "source_object_key" {
  description = "S3 object key of the uploaded agent source zip"
  value       = aws_s3_object.agent_source.key
}
