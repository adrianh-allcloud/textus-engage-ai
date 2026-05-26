###############################################################################
# Ingestion layer
#
# Flow:
#   Webhook (HubSpot/TextUs) → API Gateway → api Lambda (FastAPI)
#     → EventBridge custom bus
#       → ingest_mql / ingest_sms Lambdas (via EventBridge rules)
#
# DLQs:
#   - mql_dlq, sms_dlq receive both EventBridge target failures AND Lambda
#     async invoke failures (one DLQ per lambda, two failure modes).
###############################################################################

#############################################
# DLQs
#############################################

resource "aws_sqs_queue" "mql_dlq" {
  name                      = "${var.project_name}-mql-dlq"
  message_retention_seconds = 1209600 # 14 days
}

resource "aws_sqs_queue" "sms_dlq" {
  name                      = "${var.project_name}-sms-dlq"
  message_retention_seconds = 1209600 # 14 days
}

data "aws_iam_policy_document" "mql_dlq_access" {
  statement {
    sid    = "AllowEventBridgeSendMessage"
    effect = "Allow"
    principals {
      type        = "Service"
      identifiers = ["events.amazonaws.com"]
    }
    actions   = ["sqs:SendMessage"]
    resources = [aws_sqs_queue.mql_dlq.arn]
    condition {
      test     = "ArnEquals"
      variable = "aws:SourceArn"
      values   = [aws_cloudwatch_event_rule.mql_ingest.arn]
    }
  }
}

resource "aws_sqs_queue_policy" "mql_dlq" {
  queue_url = aws_sqs_queue.mql_dlq.id
  policy    = data.aws_iam_policy_document.mql_dlq_access.json
}

data "aws_iam_policy_document" "sms_dlq_access" {
  statement {
    sid    = "AllowEventBridgeSendMessage"
    effect = "Allow"
    principals {
      type        = "Service"
      identifiers = ["events.amazonaws.com"]
    }
    actions   = ["sqs:SendMessage"]
    resources = [aws_sqs_queue.sms_dlq.arn]
    condition {
      test     = "ArnEquals"
      variable = "aws:SourceArn"
      values   = [aws_cloudwatch_event_rule.sms_ingest.arn]
    }
  }
}

resource "aws_sqs_queue_policy" "sms_dlq" {
  queue_url = aws_sqs_queue.sms_dlq.id
  policy    = data.aws_iam_policy_document.sms_dlq_access.json
}

#############################################
# ingest_mql lambda + EventBridge rule
#############################################

data "aws_iam_policy_document" "ingest_mql" {
  statement {
    sid       = "LeadProfilesWrite"
    effect    = "Allow"
    actions   = ["dynamodb:PutItem", "dynamodb:UpdateItem", "dynamodb:GetItem"]
    resources = [var.lead_profiles_table_arn]
  }
  statement {
    sid       = "IdempotencyWrite"
    effect    = "Allow"
    actions   = ["dynamodb:PutItem", "dynamodb:GetItem", "dynamodb:UpdateItem", "dynamodb:DeleteItem"]
    resources = [var.idempotency_table_arn]
  }
  statement {
    sid       = "PublishLeadEvents"
    effect    = "Allow"
    actions   = ["events:PutEvents"]
    resources = [var.event_bus_arn]
  }
  statement {
    sid       = "WriteToAsyncFailureDlq"
    effect    = "Allow"
    actions   = ["sqs:SendMessage"]
    resources = [aws_sqs_queue.mql_dlq.arn]
  }
  statement {
    sid       = "UseKmsKey"
    effect    = "Allow"
    actions   = ["kms:Decrypt", "kms:GenerateDataKey"]
    resources = [var.kms_key_arn]
  }
}

module "ingest_mql" {
  source = "../lambda_function"

  function_name                  = "${var.project_name}-ingest-mql"
  source_dir                     = "${path.root}/../src/apps/lambdas/ingest_mql"
  timeout                        = 30
  memory_size                    = 256
  reserved_concurrent_executions = 20
  layers                         = [var.powertools_layer_arn, local.shared_schemas_layer_arn]

  environment_variables = {
    LEAD_PROFILES_TABLE     = var.lead_profiles_table_name
    EVENT_BUS_NAME          = var.event_bus_name
    IDEMPOTENCY_TABLE       = var.idempotency_table_name
    POWERTOOLS_SERVICE_NAME = "ingest-mql"
    POWERTOOLS_LOG_LEVEL    = "INFO"
  }

  inline_policy_json = data.aws_iam_policy_document.ingest_mql.json
}

resource "aws_cloudwatch_event_rule" "mql_ingest" {
  name           = "${var.project_name}-mql-ingest"
  event_bus_name = var.event_bus_name

  event_pattern = jsonencode({
    source        = ["textus.webhook"]
    "detail-type" = ["hubspot.mql.received"]
  })
}

resource "aws_cloudwatch_event_target" "mql_ingest" {
  rule           = aws_cloudwatch_event_rule.mql_ingest.name
  event_bus_name = var.event_bus_name
  arn            = module.ingest_mql.function_arn

  retry_policy {
    maximum_event_age_in_seconds = 3600
    maximum_retry_attempts       = 2
  }

  dead_letter_config {
    arn = aws_sqs_queue.mql_dlq.arn
  }
}

resource "aws_lambda_permission" "mql_ingest_eventbridge" {
  statement_id  = "AllowEventBridgeInvokeMqlIngest"
  action        = "lambda:InvokeFunction"
  function_name = module.ingest_mql.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.mql_ingest.arn
}

resource "aws_lambda_function_event_invoke_config" "ingest_mql" {
  function_name                = module.ingest_mql.function_name
  maximum_retry_attempts       = 2
  maximum_event_age_in_seconds = 3600

  destination_config {
    on_failure {
      destination = aws_sqs_queue.mql_dlq.arn
    }
  }
}

#############################################
# ingest_sms lambda + EventBridge rule
#############################################

data "aws_iam_policy_document" "ingest_sms" {
  statement {
    sid     = "MessagesReadWrite"
    effect  = "Allow"
    actions = ["dynamodb:PutItem", "dynamodb:UpdateItem", "dynamodb:Query"]
    resources = [
      var.messages_table_arn,
      "${var.messages_table_arn}/index/*",
    ]
  }
  statement {
    sid     = "SessionsWrite"
    effect  = "Allow"
    actions = ["dynamodb:PutItem", "dynamodb:UpdateItem", "dynamodb:GetItem"]
    resources = [
      var.sessions_table_arn,
      "${var.sessions_table_arn}/index/*",
    ]
  }
  statement {
    sid       = "IdempotencyWrite"
    effect    = "Allow"
    actions   = ["dynamodb:PutItem", "dynamodb:GetItem", "dynamodb:UpdateItem", "dynamodb:DeleteItem"]
    resources = [var.idempotency_table_arn]
  }
  statement {
    sid       = "PublishSmsEvents"
    effect    = "Allow"
    actions   = ["events:PutEvents"]
    resources = [var.event_bus_arn]
  }
  statement {
    sid       = "WriteToAsyncFailureDlq"
    effect    = "Allow"
    actions   = ["sqs:SendMessage"]
    resources = [aws_sqs_queue.sms_dlq.arn]
  }
  statement {
    sid       = "UseKmsKey"
    effect    = "Allow"
    actions   = ["kms:Decrypt", "kms:GenerateDataKey"]
    resources = [var.kms_key_arn]
  }
}

module "ingest_sms" {
  source = "../lambda_function"

  function_name                  = "${var.project_name}-ingest-sms"
  source_dir                     = "${path.root}/../src/apps/lambdas/ingest_sms"
  timeout                        = 30
  memory_size                    = 256
  reserved_concurrent_executions = 20
  layers                         = [var.powertools_layer_arn, local.shared_schemas_layer_arn]

  environment_variables = {
    MESSAGES_TABLE          = var.messages_table_name
    SESSIONS_TABLE          = var.sessions_table_name
    EVENT_BUS_NAME          = var.event_bus_name
    IDEMPOTENCY_TABLE       = var.idempotency_table_name
    POWERTOOLS_SERVICE_NAME = "ingest-sms"
    POWERTOOLS_LOG_LEVEL    = "INFO"
  }

  inline_policy_json = data.aws_iam_policy_document.ingest_sms.json
}

resource "aws_cloudwatch_event_rule" "sms_ingest" {
  name           = "${var.project_name}-sms-ingest"
  event_bus_name = var.event_bus_name

  event_pattern = jsonencode({
    source        = ["textus.webhook"]
    "detail-type" = ["textus.sms.inbound"]
  })
}

resource "aws_cloudwatch_event_target" "sms_ingest" {
  rule           = aws_cloudwatch_event_rule.sms_ingest.name
  event_bus_name = var.event_bus_name
  arn            = module.ingest_sms.function_arn

  retry_policy {
    maximum_event_age_in_seconds = 3600
    maximum_retry_attempts       = 2
  }

  dead_letter_config {
    arn = aws_sqs_queue.sms_dlq.arn
  }
}

resource "aws_lambda_permission" "sms_ingest_eventbridge" {
  statement_id  = "AllowEventBridgeInvokeSmsIngest"
  action        = "lambda:InvokeFunction"
  function_name = module.ingest_sms.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.sms_ingest.arn
}

resource "aws_lambda_function_event_invoke_config" "ingest_sms" {
  function_name                = module.ingest_sms.function_name
  maximum_retry_attempts       = 2
  maximum_event_age_in_seconds = 3600

  destination_config {
    on_failure {
      destination = aws_sqs_queue.sms_dlq.arn
    }
  }
}
