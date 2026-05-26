###############################################################################
# Integration layer — event-driven lambdas
#
#   - enrich_lead       (async — EventBridge triggered on lead.created)
###############################################################################

#############################################
# DLQ for async enrich failures
#############################################

resource "aws_sqs_queue" "enrich_dlq" {
  name                      = "${var.project_name}-enrich-dlq"
  message_retention_seconds = 1209600
}

data "aws_iam_policy_document" "enrich_dlq_access" {
  statement {
    sid    = "AllowEventBridgeSendMessage"
    effect = "Allow"
    principals {
      type        = "Service"
      identifiers = ["events.amazonaws.com"]
    }
    actions   = ["sqs:SendMessage"]
    resources = [aws_sqs_queue.enrich_dlq.arn]
    condition {
      test     = "ArnEquals"
      variable = "aws:SourceArn"
      values   = [aws_cloudwatch_event_rule.enrich_on_lead_created.arn]
    }
  }
}

resource "aws_sqs_queue_policy" "enrich_dlq" {
  queue_url = aws_sqs_queue.enrich_dlq.id
  policy    = data.aws_iam_policy_document.enrich_dlq_access.json
}

#############################################
# enrich_lead lambda + EventBridge rule
#############################################

data "aws_iam_policy_document" "enrich_lead" {
  statement {
    sid       = "LeadProfilesReadWrite"
    effect    = "Allow"
    actions   = ["dynamodb:GetItem", "dynamodb:UpdateItem"]
    resources = [var.lead_profiles_table_arn]
  }
  statement {
    sid       = "ReadApiSecrets"
    effect    = "Allow"
    actions   = ["secretsmanager:GetSecretValue"]
    resources = [var.api_keys_secret_arn]
  }
  statement {
    sid       = "WriteToAsyncFailureDlq"
    effect    = "Allow"
    actions   = ["sqs:SendMessage"]
    resources = [aws_sqs_queue.enrich_dlq.arn]
  }
  statement {
    sid       = "UseKmsKey"
    effect    = "Allow"
    actions   = ["kms:Decrypt", "kms:GenerateDataKey"]
    resources = [var.kms_key_arn]
  }
}

module "enrich_lead" {
  source = "../lambda_function"

  function_name                  = "${var.project_name}-enrich-lead"
  source_dir                     = "${path.root}/../src/apps/lambdas/enrich_lead"
  timeout                        = 90
  memory_size                    = 256
  reserved_concurrent_executions = 10
  layers                         = [var.powertools_layer_arn, local.shared_schemas_layer_arn]

  environment_variables = {
    LEAD_PROFILES_TABLE     = var.lead_profiles_table_name
    SECRETS_NAME            = var.api_keys_secret_name
    ZOOMINFO_BASE_URL       = "https://api.zoominfo.com"
    POWERTOOLS_SERVICE_NAME = "enrich-lead"
    POWERTOOLS_LOG_LEVEL    = "INFO"
  }

  inline_policy_json = data.aws_iam_policy_document.enrich_lead.json
}

resource "aws_cloudwatch_event_rule" "enrich_on_lead_created" {
  name           = "${var.project_name}-enrich-on-lead-created"
  event_bus_name = var.event_bus_name

  event_pattern = jsonencode({
    source        = ["textus.ingest"]
    "detail-type" = ["lead.created"]
  })
}

resource "aws_cloudwatch_event_target" "enrich_on_lead_created" {
  rule           = aws_cloudwatch_event_rule.enrich_on_lead_created.name
  event_bus_name = var.event_bus_name
  arn            = module.enrich_lead.function_arn

  retry_policy {
    maximum_event_age_in_seconds = 7200
    maximum_retry_attempts       = 2
  }

  dead_letter_config {
    arn = aws_sqs_queue.enrich_dlq.arn
  }
}

resource "aws_lambda_permission" "enrich_lead_eventbridge" {
  statement_id  = "AllowEventBridgeInvokeEnrichLead"
  action        = "lambda:InvokeFunction"
  function_name = module.enrich_lead.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.enrich_on_lead_created.arn
}

resource "aws_lambda_function_event_invoke_config" "enrich_lead" {
  function_name                = module.enrich_lead.function_name
  maximum_retry_attempts       = 2
  maximum_event_age_in_seconds = 7200

  destination_config {
    on_failure {
      destination = aws_sqs_queue.enrich_dlq.arn
    }
  }
}
