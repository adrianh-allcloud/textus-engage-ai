###############################################################################
# Scheduler poller Lambda
#
# EventBridge Schedule (rate=1 minute)
#   ──► scheduler_poller Lambda
#       ──► flips scheduled rows whose timestamp <= now to sending
#           (then DDB stream carries them through the dispatcher path)
###############################################################################

data "aws_iam_policy_document" "scheduler_poller" {
  statement {
    sid    = "MessagesQueryUpdate"
    effect = "Allow"
    actions = [
      "dynamodb:GetItem",
      "dynamodb:UpdateItem",
      "dynamodb:Query",
    ]
    resources = [
      var.messages_table_arn,
      "${var.messages_table_arn}/index/*",
    ]
  }
  statement {
    sid       = "UseKmsKey"
    effect    = "Allow"
    actions   = ["kms:Decrypt", "kms:GenerateDataKey"]
    resources = [var.kms_key_arn]
  }
}

module "scheduler_poller" {
  source = "../lambda_function"

  function_name                  = "${var.project_name}-scheduler-poller"
  source_dir                     = "${path.root}/../src/apps/lambdas/scheduler_poller"
  timeout                        = 60
  memory_size                    = 256
  reserved_concurrent_executions = 1 # Only one poller run at a time; avoids races on the same row.
  layers                         = [var.powertools_layer_arn, local.shared_schemas_layer_arn]

  environment_variables = {
    MESSAGES_TABLE          = var.messages_table_name
    POWERTOOLS_SERVICE_NAME = "scheduler-poller"
    POWERTOOLS_LOG_LEVEL    = "INFO"
  }

  inline_policy_json = data.aws_iam_policy_document.scheduler_poller.json
}

#############################################
# EventBridge Schedule → scheduler poller lambda
#############################################

resource "aws_iam_role" "scheduler_invoke_lambda" {
  name = "${var.project_name}-scheduler-invoke-lambda"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "scheduler.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "scheduler_invoke_lambda" {
  name = "InvokeSchedulerPoller"
  role = aws_iam_role.scheduler_invoke_lambda.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["lambda:InvokeFunction"]
      Resource = module.scheduler_poller.function_arn
    }]
  })
}

resource "aws_scheduler_schedule" "message_poller" {
  name                         = "${var.project_name}-message-poller"
  schedule_expression          = "rate(1 minute)"
  schedule_expression_timezone = "UTC"

  flexible_time_window {
    mode = "OFF"
  }

  target {
    arn      = module.scheduler_poller.function_arn
    role_arn = aws_iam_role.scheduler_invoke_lambda.arn
  }
}
