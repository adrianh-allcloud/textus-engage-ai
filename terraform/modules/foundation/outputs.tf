data "aws_region" "current" {}

output "kms_key_arn" {
  value = aws_kms_key.data.arn
}

output "kms_key_id" {
  value = aws_kms_key.data.id
}

output "event_bus_name" {
  value = aws_cloudwatch_event_bus.lead_events.name
}

output "event_bus_arn" {
  value = aws_cloudwatch_event_bus.lead_events.arn
}

output "knowledge_base_bucket" {
  value = aws_s3_bucket.knowledge_base.id
}

output "knowledge_base_bucket_arn" {
  value = aws_s3_bucket.knowledge_base.arn
}

output "docs_bucket" {
  value = aws_s3_bucket.docs.id
}

output "powertools_layer_arn" {
  value = "arn:aws:lambda:${data.aws_region.current.region}:017000801446:layer:AWSLambdaPowertoolsPythonV3-python312-x86_64:${var.powertools_layer_version}"
}
