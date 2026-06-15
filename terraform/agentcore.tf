# AgentCore — wires the agentcore_runtime module with the build context.
# Kept at root (not in compute) because it depends on module.api's api_url.

# Build-context bundle. Adding a new agent source file requires another `source` block.
data "archive_file" "agent_source" {
  type        = "zip"
  output_path = "${path.root}/.terraform/agent-code.zip"

  source {
    content  = file("${path.root}/../Dockerfile")
    filename = "Dockerfile"
  }

  source {
    content  = file("${path.root}/../pyproject.toml")
    filename = "pyproject.toml"
  }

  source {
    content  = file("${path.root}/../uv.lock")
    filename = "uv.lock"
  }

  source {
    content  = file("${path.root}/../src/apps/__init__.py")
    filename = "src/apps/__init__.py"
  }

  source {
    content  = file("${path.root}/../src/apps/agents/__init__.py")
    filename = "src/apps/agents/__init__.py"
  }

  source {
    content  = file("${path.root}/../src/apps/agents/lead_qualification/__init__.py")
    filename = "src/apps/agents/lead_qualification/__init__.py"
  }

  source {
    content  = file("${path.root}/../src/apps/agents/lead_qualification/agent.py")
    filename = "src/apps/agents/lead_qualification/agent.py"
  }

  source {
    content  = file("${path.root}/../src/apps/agents/lead_qualification/tools.py")
    filename = "src/apps/agents/lead_qualification/tools.py"
  }

  source {
    content  = file("${path.root}/../src/apps/agents/lead_qualification/services/__init__.py")
    filename = "src/apps/agents/lead_qualification/services/__init__.py"
  }

  source {
    content  = file("${path.root}/../src/apps/agents/lead_qualification/services/lead_context.py")
    filename = "src/apps/agents/lead_qualification/services/lead_context.py"
  }

  source {
    content  = file("${path.root}/../src/lib/__init__.py")
    filename = "src/lib/__init__.py"
  }

  source {
    content  = file("${path.root}/../src/lib/schemas/__init__.py")
    filename = "src/lib/schemas/__init__.py"
  }

  source {
    content  = file("${path.root}/../src/lib/time.py")
    filename = "src/lib/time.py"
  }

  source {
    content  = file("${path.root}/../src/lib/enums.py")
    filename = "src/lib/enums.py"
  }

  source {
    content  = file("${path.root}/../src/lib/schemas/leads.py")
    filename = "src/lib/schemas/leads.py"
  }

  source {
    content  = file("${path.root}/../src/lib/schemas/messages.py")
    filename = "src/lib/schemas/messages.py"
  }

  source {
    content  = file("${path.root}/../src/lib/schemas/sessions.py")
    filename = "src/lib/schemas/sessions.py"
  }

  source {
    content  = file("${path.root}/../src/lib/schemas/decision_logs.py")
    filename = "src/lib/schemas/decision_logs.py"
  }
}

module "agentcore_runtime" {
  source = "./modules/agentcore_runtime"

  name_prefix       = local.agentcore_prefix
  agent_name        = var.agent_name
  agent_description = var.agentcore_description
  # Default to source-archive MD5 so each content change becomes a new immutable ECR tag.
  image_tag    = var.image_tag != "" ? var.image_tag : data.archive_file.agent_source.output_md5
  network_mode = var.network_mode
  # Table names must be set at import time (pynamodb models read os.environ in Meta).
  environment_variables = merge(
    {
      MESSAGES_TABLE      = module.data.messages_table_name
      LEAD_PROFILES_TABLE = module.data.lead_profiles_table_name
      SECRETS_NAME        = module.data.api_keys_secret_name
      API_BASE_URL        = module.api.api_url
      KNOWLEDGE_BASE_ID   = module.knowledge_base.knowledge_base_id
    },
    var.agentcore_environment_variables,
  )
  ecr_repository_name     = var.ecr_repository_name
  source_archive_path     = data.archive_file.agent_source.output_path
  source_archive_md5      = data.archive_file.agent_source.output_md5
  build_image_script_path = "${path.root}/../scripts/build-image.sh"
  region                  = local.region
  account_id              = local.account_id
}

# App-specific permissions on the agent role (DDB + KMS + secrets + KB).
# The module itself grants only generic runtime perms.

data "aws_iam_policy_document" "agent_app_perms" {
  statement {
    sid    = "MessagesReadWrite"
    effect = "Allow"
    actions = [
      "dynamodb:GetItem",
      "dynamodb:Query",
      "dynamodb:PutItem",
      "dynamodb:UpdateItem",
    ]
    resources = [
      module.data.messages_table_arn,
      "${module.data.messages_table_arn}/index/*",
    ]
  }
  statement {
    sid       = "LeadProfilesRead"
    effect    = "Allow"
    actions   = ["dynamodb:GetItem", "dynamodb:Query"]
    resources = [module.data.lead_profiles_table_arn]
  }
  statement {
    sid       = "UseKmsKey"
    effect    = "Allow"
    actions   = ["kms:Decrypt", "kms:GenerateDataKey"]
    resources = [module.foundation.kms_key_arn]
  }
  statement {
    sid       = "ReadApiKeys"
    effect    = "Allow"
    actions   = ["secretsmanager:GetSecretValue"]
    resources = [module.data.api_keys_secret_arn]
  }
  statement {
    sid       = "RetrieveKnowledgeBase"
    effect    = "Allow"
    actions   = ["bedrock:Retrieve"]
    resources = [module.knowledge_base.knowledge_base_arn]
  }
}

resource "aws_iam_role_policy" "agent_app_perms" {
  name   = "LeadQualAgentAppPerms"
  role   = module.agentcore_runtime.execution_role_name
  policy = data.aws_iam_policy_document.agent_app_perms.json
}
