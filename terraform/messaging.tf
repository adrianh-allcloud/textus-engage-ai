###############################################################################
# Dispatcher + agent worker — kept at root to avoid circular dependencies
# between agentcore_runtime (needs api_url from module.api) and
# agent_worker (needs agentcore_runtime_arn) and dispatch_messages
# (references agent_worker.function_arn/name).
#
# The scheduler_poller Lambda lives in modules/compute/messaging.tf.
###############################################################################

#############################################
# DLQ for dispatcher failures
#############################################

resource "aws_sqs_queue" "dispatch_dlq" {
  name                      = "${var.project_name}-dispatch-dlq"
  message_retention_seconds = 1209600 # 14 days
}

#############################################
# Agent worker Lambda (async — owns the slow AgentCore invoke)
#
# Invoked fire-and-forget by dispatch_messages so the DDB stream consumer
# doesn't block on bedrock-agentcore:InvokeAgentRuntime (~5–15s per call).
#############################################

resource "aws_sqs_queue" "agent_worker_dlq" {
  name                      = "${var.project_name}-agent-worker-dlq"
  message_retention_seconds = 1209600 # 14 days
}

data "aws_iam_policy_document" "agent_worker" {
  statement {
    sid     = "MessagesReadWriteQuery"
    effect  = "Allow"
    actions = ["dynamodb:GetItem", "dynamodb:UpdateItem", "dynamodb:Query"]
    resources = [
      module.data.messages_table_arn,
      "${module.data.messages_table_arn}/index/*",
    ]
  }
  statement {
    sid       = "InvokeAgentCore"
    effect    = "Allow"
    actions   = ["bedrock-agentcore:InvokeAgentRuntime"]
    resources = [
      module.agentcore_runtime.runtime_arn,
      "${module.agentcore_runtime.runtime_arn}/runtime-endpoint/*",
    ]
  }
  statement {
    sid       = "WriteAgentWorkerDlq"
    effect    = "Allow"
    actions   = ["sqs:SendMessage"]
    resources = [aws_sqs_queue.agent_worker_dlq.arn]
  }
  statement {
    sid       = "UseKmsKey"
    effect    = "Allow"
    actions   = ["kms:Decrypt", "kms:GenerateDataKey"]
    resources = [module.foundation.kms_key_arn]
  }
}

module "agent_worker" {
  source = "./modules/lambda_function"

  function_name                  = "${var.project_name}-agent-worker"
  source_dir                     = "${path.root}/../src/apps/lambdas/agent_worker"
  # The synchronous AgentCore invoke is the entire job; give it generous
  # headroom over Bedrock latency without leaving zombie billable time.
  timeout                        = 120
  memory_size                    = 512
  reserved_concurrent_executions = 20
  layers                         = [module.foundation.powertools_layer_arn, module.compute.shared_schemas_layer_arn]

  environment_variables = {
    MESSAGES_TABLE          = module.data.messages_table_name
    AGENTCORE_RUNTIME_ARN   = module.agentcore_runtime.runtime_arn
    POWERTOOLS_SERVICE_NAME = "agent-worker"
    POWERTOOLS_LOG_LEVEL    = "INFO"
  }

  inline_policy_json = data.aws_iam_policy_document.agent_worker.json
}

resource "aws_lambda_function_event_invoke_config" "agent_worker" {
  function_name                = module.agent_worker.function_name
  maximum_retry_attempts       = 2
  maximum_event_age_in_seconds = 3600

  destination_config {
    on_failure {
      destination = aws_sqs_queue.agent_worker_dlq.arn
    }
  }
}

#############################################
# Dispatcher Lambda
#############################################

data "aws_iam_policy_document" "dispatch_messages" {
  statement {
    sid    = "ReadDDBStream"
    effect = "Allow"
    actions = [
      "dynamodb:DescribeStream",
      "dynamodb:GetRecords",
      "dynamodb:GetShardIterator",
    ]
    resources = [module.data.messages_stream_arn]
  }
  statement {
    sid       = "ListStreams"
    effect    = "Allow"
    actions   = ["dynamodb:ListStreams"]
    resources = ["*"]
  }
  statement {
    sid    = "MessagesReadWriteQuery"
    effect = "Allow"
    actions = [
      "dynamodb:GetItem",
      "dynamodb:PutItem",
      "dynamodb:UpdateItem",
      "dynamodb:Query",
    ]
    resources = [
      module.data.messages_table_arn,
      "${module.data.messages_table_arn}/index/*",
    ]
  }
  statement {
    sid       = "ReadApiSecrets"
    effect    = "Allow"
    actions   = ["secretsmanager:GetSecretValue"]
    resources = [module.data.api_keys_secret_arn]
  }
  statement {
    sid       = "InvokeAgentWorker"
    effect    = "Allow"
    actions   = ["lambda:InvokeFunction"]
    resources = [module.agent_worker.function_arn]
  }
  statement {
    sid       = "WriteDispatchDlq"
    effect    = "Allow"
    actions   = ["sqs:SendMessage"]
    resources = [aws_sqs_queue.dispatch_dlq.arn]
  }
  statement {
    sid       = "UseKmsKey"
    effect    = "Allow"
    actions   = ["kms:Decrypt", "kms:GenerateDataKey"]
    resources = [module.foundation.kms_key_arn]
  }
}

module "dispatch_messages" {
  source = "./modules/lambda_function"

  function_name                  = "${var.project_name}-dispatch-messages"
  source_dir                     = "${path.root}/../src/apps/lambdas/dispatch_messages"
  timeout                        = 60
  memory_size                    = 512
  reserved_concurrent_executions = 10
  layers                         = [module.foundation.powertools_layer_arn, module.compute.shared_schemas_layer_arn]

  environment_variables = {
    MESSAGES_TABLE          = module.data.messages_table_name
    AGENT_WORKER_FUNCTION   = module.agent_worker.function_name
    SECRETS_NAME            = module.data.api_keys_secret_name
    POWERTOOLS_SERVICE_NAME = "dispatch-messages"
    POWERTOOLS_LOG_LEVEL    = "INFO"
  }

  inline_policy_json = data.aws_iam_policy_document.dispatch_messages.json
}

#############################################
# DDB stream → dispatcher Lambda
#############################################

resource "aws_lambda_event_source_mapping" "dispatch_stream" {
  event_source_arn                   = module.data.messages_stream_arn
  function_name                      = module.dispatch_messages.function_arn
  starting_position                  = "LATEST"
  batch_size                         = 10
  maximum_batching_window_in_seconds = 1
  bisect_batch_on_function_error     = true

  filter_criteria {
    filter {
      pattern = jsonencode({
        eventName = ["INSERT", "MODIFY"]
      })
    }
  }

  destination_config {
    on_failure {
      destination_arn = aws_sqs_queue.dispatch_dlq.arn
    }
  }

  function_response_types = ["ReportBatchItemFailures"]
}
