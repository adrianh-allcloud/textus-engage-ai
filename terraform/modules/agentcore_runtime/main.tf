###############################################################################
# AgentCore runtime module
#
# Owns the full agent-image build + runtime stack: ECR repository, S3 source
# bucket, CodeBuild project (ARM64), agent execution IAM role, CodeBuild IAM
# role, and the AgentCore runtime itself. Caller provides the zipped build
# context (Dockerfile + uv project files + agent package) via
# `source_archive_path` and the helper script to drive CodeBuild.
###############################################################################

#############################################
# ECR
#############################################

resource "aws_ecr_repository" "agent" {
  name                 = "${var.name_prefix}-${var.ecr_repository_name}"
  image_tag_mutability = "MUTABLE"

  encryption_configuration {
    encryption_type = "AES256"
  }

  image_scanning_configuration {
    scan_on_push = true
  }

  tags = merge(var.tags, {
    Name   = "${var.name_prefix}-${var.ecr_repository_name}"
    Module = "AgentCore"
  })
}

resource "aws_ecr_lifecycle_policy" "agent" {
  repository = aws_ecr_repository.agent.name
  policy = jsonencode({
    rules = [{
      rulePriority = 1
      description  = "Keep last ${var.ecr_image_retention_count} images (tagged or untagged)"
      selection = {
        tagStatus   = "any"
        countType   = "imageCountMoreThan"
        countNumber = var.ecr_image_retention_count
      }
      action = { type = "expire" }
    }]
  })
}

#############################################
# S3 source bucket
#############################################

resource "aws_s3_bucket" "agent_source" {
  bucket        = "${var.name_prefix}-agent-source-${var.account_id}"
  force_destroy = true

  tags = merge(var.tags, {
    Name    = "${var.name_prefix}-agent-source"
    Purpose = "Store agent source code for CodeBuild"
  })
}

resource "aws_s3_bucket_public_access_block" "agent_source" {
  bucket = aws_s3_bucket.agent_source.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "agent_source" {
  bucket = aws_s3_bucket.agent_source.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_object" "agent_source" {
  bucket = aws_s3_bucket.agent_source.id
  key    = "agent-code-${var.source_archive_md5}.zip"
  source = var.source_archive_path
  etag   = var.source_archive_md5

  tags = merge(var.tags, {
    Name = "agent-source-code"
    MD5  = var.source_archive_md5
  })
}

#############################################
# CodeBuild IAM
#############################################

resource "aws_iam_role" "image_build" {
  name = "${var.name_prefix}-codebuild-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "codebuild.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })

  tags = merge(var.tags, {
    Name   = "${var.name_prefix}-codebuild-role"
    Module = "AgentCore"
  })
}

resource "aws_iam_role_policy" "image_build" {
  name = "CodeBuildPolicy"
  role = aws_iam_role.image_build.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "CloudWatchLogs"
        Effect   = "Allow"
        Action   = ["logs:CreateLogGroup", "logs:CreateLogStream", "logs:PutLogEvents"]
        Resource = "arn:aws:logs:${var.region}:${var.account_id}:log-group:/aws/codebuild/*:*"
      },
      {
        Sid    = "ECRRepoAccess"
        Effect = "Allow"
        Action = [
          "ecr:BatchCheckLayerAvailability",
          "ecr:GetDownloadUrlForLayer",
          "ecr:BatchGetImage",
          "ecr:PutImage",
          "ecr:InitiateLayerUpload",
          "ecr:UploadLayerPart",
          "ecr:CompleteLayerUpload",
        ]
        Resource = aws_ecr_repository.agent.arn
      },
      {
        Sid      = "ECRTokenAccess"
        Effect   = "Allow"
        Action   = ["ecr:GetAuthorizationToken"]
        Resource = "*"
      },
      {
        Sid      = "S3SourceAccess"
        Effect   = "Allow"
        Action   = ["s3:GetObject", "s3:GetObjectVersion"]
        Resource = "${aws_s3_bucket.agent_source.arn}/*"
      },
      {
        Sid      = "S3BucketAccess"
        Effect   = "Allow"
        Action   = ["s3:ListBucket", "s3:GetBucketLocation"]
        Resource = aws_s3_bucket.agent_source.arn
      },
    ]
  })
}

#############################################
# CodeBuild project
#############################################

resource "aws_codebuild_project" "agent_image" {
  name          = "${var.name_prefix}-${var.ecr_repository_name}-build"
  description   = "Build agent Docker image for ${var.name_prefix}"
  service_role  = aws_iam_role.image_build.arn
  build_timeout = 60

  artifacts {
    type = "NO_ARTIFACTS"
  }

  environment {
    compute_type                = "BUILD_GENERAL1_LARGE"
    image                       = "aws/codebuild/amazonlinux2-aarch64-standard:3.0"
    type                        = "ARM_CONTAINER"
    privileged_mode             = true
    image_pull_credentials_type = "CODEBUILD"

    environment_variable {
      name  = "AWS_DEFAULT_REGION"
      value = var.region
    }

    environment_variable {
      name  = "AWS_ACCOUNT_ID"
      value = var.account_id
    }

    environment_variable {
      name  = "IMAGE_REPO_NAME"
      value = aws_ecr_repository.agent.name
    }

    environment_variable {
      name  = "IMAGE_TAG"
      value = var.image_tag
    }

    environment_variable {
      name  = "STACK_NAME"
      value = var.name_prefix
    }
  }

  source {
    type      = "S3"
    location  = "${aws_s3_bucket.agent_source.id}/${aws_s3_object.agent_source.key}"
    buildspec = file("${path.module}/buildspec.yml")
  }

  logs_config {
    cloudwatch_logs {
      group_name = "/aws/codebuild/${var.name_prefix}-${var.ecr_repository_name}-build"
    }
  }

  tags = merge(var.tags, {
    Name   = "${var.name_prefix}-build"
    Module = "AgentCore"
  })
}

# CodeBuild does not auto-start when its source location changes. The
# project's `source.location` includes the MD5 in the key, so Terraform
# tracks the source change in plan, but actually running a build requires
# this null_resource. The trigger set is what actually rebuilds the image
# when source changes; do not delete it as "redundant".
resource "null_resource" "trigger_build" {
  triggers = {
    build_project   = aws_codebuild_project.agent_image.id
    image_tag       = var.image_tag
    ecr_repository  = aws_ecr_repository.agent.id
    source_code_md5 = var.source_archive_md5
  }

  provisioner "local-exec" {
    command = "\"${var.build_image_script_path}\" \"${aws_codebuild_project.agent_image.name}\" \"${var.region}\" \"${aws_ecr_repository.agent.name}\" \"${var.image_tag}\" \"${aws_ecr_repository.agent.repository_url}\""
  }

  depends_on = [
    aws_codebuild_project.agent_image,
    aws_ecr_repository.agent,
    aws_iam_role_policy.image_build,
    aws_s3_object.agent_source,
  ]
}

#############################################
# Agent execution IAM
#############################################

resource "aws_iam_role" "agent_execution" {
  name = "${var.name_prefix}-agent-execution-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid    = "AssumeRolePolicy"
      Effect = "Allow"
      Principal = {
        Service = "bedrock-agentcore.amazonaws.com"
      }
      Action = "sts:AssumeRole"
      Condition = {
        StringEquals = { "aws:SourceAccount" = var.account_id }
        ArnLike      = { "aws:SourceArn" = "arn:aws:bedrock-agentcore:${var.region}:${var.account_id}:*" }
      }
    }]
  })

  tags = merge(var.tags, {
    Name   = "${var.name_prefix}-agent-execution-role"
    Module = "AgentCore"
  })
}

# AWS-managed BedrockAgentCoreFullAccess + the inline AgentCoreExecutionPolicy
# below intentionally overlap. The managed policy is required by AWS for the
# agent to assume its execution role correctly; the inline policy adds the
# repo-scoped ECR / Bedrock model / X-Ray permissions needed at runtime.
# Removing either may break the runtime — keep both and rely on AWS to scope
# the managed policy at the AgentCore service boundary.
resource "aws_iam_role_policy_attachment" "agent_execution_managed" {
  role       = aws_iam_role.agent_execution.name
  policy_arn = "arn:aws:iam::aws:policy/BedrockAgentCoreFullAccess"
}

resource "aws_iam_role_policy" "agent_execution" {
  name = "AgentCoreExecutionPolicy"
  role = aws_iam_role.agent_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "ECRImageAccess"
        Effect = "Allow"
        Action = [
          "ecr:BatchGetImage",
          "ecr:GetDownloadUrlForLayer",
          "ecr:BatchCheckLayerAvailability",
        ]
        Resource = aws_ecr_repository.agent.arn
      },
      {
        Sid      = "ECRTokenAccess"
        Effect   = "Allow"
        Action   = ["ecr:GetAuthorizationToken"]
        Resource = "*"
      },
      {
        Sid    = "CloudWatchLogs"
        Effect = "Allow"
        Action = [
          "logs:DescribeLogStreams",
          "logs:CreateLogGroup",
          "logs:DescribeLogGroups",
          "logs:CreateLogStream",
          "logs:PutLogEvents",
        ]
        Resource = "arn:aws:logs:${var.region}:${var.account_id}:log-group:/aws/bedrock-agentcore/runtimes/*:*"
      },
      {
        Sid    = "XRayTracing"
        Effect = "Allow"
        Action = [
          "xray:PutTraceSegments",
          "xray:PutTelemetryRecords",
          "xray:GetSamplingRules",
          "xray:GetSamplingTargets",
        ]
        Resource = "*"
      },
      {
        Sid      = "CloudWatchMetrics"
        Effect   = "Allow"
        Action   = ["cloudwatch:PutMetricData"]
        Resource = "*"
        Condition = {
          StringEquals = { "cloudwatch:namespace" = "bedrock-agentcore" }
        }
      },
      {
        Sid    = "BedrockModelInvocation"
        Effect = "Allow"
        Action = [
          "bedrock:InvokeModel",
          "bedrock:InvokeModelWithResponseStream",
          "bedrock:Converse",
          "bedrock:ConverseStream",
          # Strands calls CountTokens against the inference profile to track
          # context-window usage before each model call. Without this the
          # agent fails with AccessDeniedException before invoking the model.
          "bedrock:CountTokens",
        ]
        Resource = "*"
      },
      {
        # Required because Bedrock validates the model's Marketplace
        # subscription on each Converse/InvokeModel call against the caller
        # role. Without these the runtime hits "AccessDeniedException ...
        # aws-marketplace:ViewSubscriptions, aws-marketplace:Subscribe".
        # See https://docs.aws.amazon.com/bedrock/latest/userguide/model-access-permissions.html
        Sid    = "BedrockMarketplaceSubscriptionChecks"
        Effect = "Allow"
        Action = [
          "aws-marketplace:ViewSubscriptions",
          "aws-marketplace:Subscribe",
          "aws-marketplace:Unsubscribe",
        ]
        Resource = "*"
      },
      {
        Sid    = "GetAgentAccessToken"
        Effect = "Allow"
        Action = [
          "bedrock-agentcore:GetWorkloadAccessToken",
          "bedrock-agentcore:GetWorkloadAccessTokenForJWT",
          "bedrock-agentcore:GetWorkloadAccessTokenForUserId",
        ]
        Resource = [
          "arn:aws:bedrock-agentcore:${var.region}:${var.account_id}:workload-identity-directory/default",
          "arn:aws:bedrock-agentcore:${var.region}:${var.account_id}:workload-identity-directory/default/workload-identity/*",
        ]
      },
    ]
  })
}

#############################################
# AgentCore runtime
#############################################

resource "aws_bedrockagentcore_agent_runtime" "this" {
  agent_runtime_name = var.agent_name
  description        = var.agent_description
  role_arn           = aws_iam_role.agent_execution.arn

  agent_runtime_artifact {
    container_configuration {
      container_uri = "${aws_ecr_repository.agent.repository_url}:${var.image_tag}"
    }
  }

  network_configuration {
    network_mode = var.network_mode
  }

  environment_variables = merge(
    {
      AWS_REGION         = var.region
      AWS_DEFAULT_REGION = var.region
    },
    var.environment_variables,
  )

  tags = var.tags

  depends_on = [
    null_resource.trigger_build,
    aws_iam_role_policy.agent_execution,
    aws_iam_role_policy_attachment.agent_execution_managed,
  ]
}
