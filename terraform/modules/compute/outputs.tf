output "shared_schemas_layer_arn" {
  description = "ARN of the lib/schemas Lambda Layer (versioned)"
  value       = aws_lambda_layer_version.shared_schemas.arn
}
