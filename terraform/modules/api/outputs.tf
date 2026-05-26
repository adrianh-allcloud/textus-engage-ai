data "aws_region" "current" {}

output "api_url" {
  value = "https://${aws_api_gateway_rest_api.api.id}.execute-api.${data.aws_region.current.region}.amazonaws.com/${aws_api_gateway_stage.v1.stage_name}"
}

output "api_function_arn" {
  value = module.api.function_arn
}

output "api_runtime_layer_arn" {
  description = "ARN of the api-runtime Lambda Layer (versioned)"
  value       = aws_lambda_layer_version.api_runtime.arn
}

output "rest_api_id" {
  value = aws_api_gateway_rest_api.api.id
}

output "stage_name" {
  value = aws_api_gateway_stage.v1.stage_name
}
