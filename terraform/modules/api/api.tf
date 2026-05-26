###############################################################################
# API service — FastAPI + Mangum + Lambda + API Gateway REST API
###############################################################################

data "aws_iam_policy_document" "api" {
  statement {
    sid     = "ReadSecret"
    effect  = "Allow"
    actions = ["secretsmanager:GetSecretValue"]
    resources = [var.api_keys_secret_arn]
  }
  statement {
    sid     = "PublishEvents"
    effect  = "Allow"
    actions = ["events:PutEvents"]
    resources = [var.event_bus_arn]
  }
  statement {
    sid     = "ReadLeadProfilesAndMessages"
    effect  = "Allow"
    actions = ["dynamodb:GetItem", "dynamodb:Query"]
    resources = [
      var.lead_profiles_table_arn,
      var.messages_table_arn,
      "${var.messages_table_arn}/index/*",
    ]
  }
  statement {
    sid     = "WriteMessagesForSendSms"
    effect  = "Allow"
    actions = ["dynamodb:PutItem", "dynamodb:UpdateItem"]
    resources = [var.messages_table_arn]
  }
  statement {
    sid     = "UseKmsKey"
    effect  = "Allow"
    actions = ["kms:Decrypt", "kms:GenerateDataKey"]
    resources = [var.kms_key_arn]
  }
}

module "api" {
  source = "../lambda_function"

  function_name = "${var.project_name}-api"
  source_dir    = "${path.root}/../src"
  handler       = "apps.api.main.handler"
  runtime       = "python3.12"
  timeout       = 30
  memory_size   = 512
  layers        = [var.powertools_layer_arn, var.shared_schemas_layer_arn, local.api_runtime_layer_arn]

  environment_variables = {
    SECRETS_NAME            = var.api_keys_secret_name
    EVENT_BUS_NAME          = var.event_bus_name
    LEAD_PROFILES_TABLE     = var.lead_profiles_table_name
    MESSAGES_TABLE          = var.messages_table_name
    SESSIONS_TABLE          = var.sessions_table_name
    DECISION_LOGS_TABLE     = var.decision_logs_table_name
    POWERTOOLS_SERVICE_NAME = "api"
    POWERTOOLS_LOG_LEVEL    = "INFO"
    # Keep in sync with aws_api_gateway_stage.v1.stage_name (see api_gateway.tf).
    # Hardcoded to break a dep cycle: lambda env → stage → deployment → integration → lambda.
    API_ROOT_PATH = "/v1"
  }

  inline_policy_json = data.aws_iam_policy_document.api.json
}

# Allow API Gateway (REST) to invoke the api Lambda.
resource "aws_lambda_permission" "api_gateway_invoke_api" {
  statement_id  = "AllowExecutionFromAPIGateway"
  action        = "lambda:InvokeFunction"
  function_name = module.api.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_api_gateway_rest_api.api.execution_arn}/*/*"
}
