data "aws_caller_identity" "current" {}

locals {
  account_id      = data.aws_caller_identity.current.account_id
  index_script    = var.create_index_script_path != "" ? var.create_index_script_path : "${path.module}/scripts/create_oss_index.py"
  embed_model_arn = "arn:aws:bedrock:${var.region}::foundation-model/amazon.titan-embed-text-v2:0"
}

#############################################
# AOSS security policies + collection
#############################################

resource "aws_opensearchserverless_security_policy" "encryption" {
  name = "${var.collection_name}-enc"
  type = "encryption"
  policy = jsonencode({
    Rules       = [{ ResourceType = "collection", Resource = ["collection/${var.collection_name}"] }]
    AWSOwnedKey = true
  })
}

resource "aws_opensearchserverless_security_policy" "network" {
  name = "${var.collection_name}-net"
  type = "network"
  policy = jsonencode([{
    Rules = [
      { ResourceType = "collection", Resource = ["collection/${var.collection_name}"] },
      { ResourceType = "dashboard", Resource = ["collection/${var.collection_name}"] },
    ]
    AllowFromPublic = true
  }])
}

resource "aws_opensearchserverless_collection" "this" {
  name = var.collection_name
  type = "VECTORSEARCH"

  depends_on = [
    aws_opensearchserverless_security_policy.encryption,
    aws_opensearchserverless_security_policy.network,
  ]
}

#############################################
# KB service IAM role
#############################################

resource "aws_iam_role" "kb" {
  name = "${var.name}-kb-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "bedrock.amazonaws.com" }
      Action    = "sts:AssumeRole"
      Condition = { StringEquals = { "aws:SourceAccount" = local.account_id } }
    }]
  })
}

resource "aws_iam_role_policy" "kb" {
  name = "kb-policy"
  role = aws_iam_role.kb.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "S3Read"
        Effect   = "Allow"
        Action   = ["s3:GetObject", "s3:ListBucket"]
        Resource = [var.knowledge_base_bucket_arn, "${var.knowledge_base_bucket_arn}/*"]
      },
      {
        Sid      = "KmsDecrypt"
        Effect   = "Allow"
        Action   = ["kms:Decrypt"]
        Resource = [var.kms_key_arn]
      },
      {
        Sid      = "InvokeEmbeddingModel"
        Effect   = "Allow"
        Action   = ["bedrock:InvokeModel"]
        Resource = [local.embed_model_arn]
      },
      {
        Sid      = "AossAccess"
        Effect   = "Allow"
        Action   = ["aoss:APIAccessAll"]
        Resource = ["arn:aws:aoss:${var.region}:${local.account_id}:collection/${aws_opensearchserverless_collection.this.id}"]
      },
    ]
  })
}

#############################################
# AOSS data-access policy (KB role + deploy principal)
#############################################

resource "aws_opensearchserverless_access_policy" "data" {
  name = "${var.collection_name}-data"
  type = "data"
  # Use explicit permission names, not "aoss:*": AOSS stores the wildcard but
  # its data-plane authorizer does not expand it for actions like CreateIndex,
  # which yields 403 Forbidden on index creation. These are also exactly the
  # permissions Bedrock KB ingestion needs (read/write/describe documents).
  policy = jsonencode([{
    Rules = [
      {
        ResourceType = "index"
        Resource     = ["index/${var.collection_name}/*"]
        Permission = [
          "aoss:CreateIndex",
          "aoss:DeleteIndex",
          "aoss:UpdateIndex",
          "aoss:DescribeIndex",
          "aoss:ReadDocument",
          "aoss:WriteDocument",
        ]
      },
      {
        ResourceType = "collection"
        Resource     = ["collection/${var.collection_name}"]
        Permission = [
          "aoss:CreateCollectionItems",
          "aoss:DeleteCollectionItems",
          "aoss:UpdateCollectionItems",
          "aoss:DescribeCollectionItems",
        ]
      },
    ]
    Principal = [aws_iam_role.kb.arn, data.aws_caller_identity.current.arn]
  }])
}

#############################################
# Vector index (provider can't create it)
#############################################

resource "time_sleep" "wait_access_policy" {
  depends_on      = [aws_opensearchserverless_access_policy.data]
  create_duration = "60s"
}

resource "null_resource" "create_index" {
  triggers = {
    collection = aws_opensearchserverless_collection.this.id
    index_name = var.index_name
  }

  provisioner "local-exec" {
    command = "python3 ${local.index_script} ${aws_opensearchserverless_collection.this.collection_endpoint} ${var.index_name} ${var.region}"
  }

  depends_on = [time_sleep.wait_access_policy]
}

#############################################
# Bedrock Knowledge Base + S3 data source
#############################################

resource "aws_bedrockagent_knowledge_base" "this" {
  name     = var.name
  role_arn = aws_iam_role.kb.arn

  knowledge_base_configuration {
    type = "VECTOR"
    vector_knowledge_base_configuration {
      embedding_model_arn = local.embed_model_arn
    }
  }

  storage_configuration {
    type = "OPENSEARCH_SERVERLESS"
    opensearch_serverless_configuration {
      collection_arn    = aws_opensearchserverless_collection.this.arn
      vector_index_name = var.index_name
      field_mapping {
        vector_field   = "bedrock-knowledge-base-vector"
        text_field     = "AMAZON_BEDROCK_TEXT_CHUNK"
        metadata_field = "AMAZON_BEDROCK_METADATA"
      }
    }
  }

  depends_on = [null_resource.create_index, aws_iam_role_policy.kb]
}

resource "aws_bedrockagent_data_source" "textus_docs" {
  knowledge_base_id = aws_bedrockagent_knowledge_base.this.id
  name              = "textus-docs"

  data_source_configuration {
    type = "S3"
    s3_configuration {
      bucket_arn         = var.knowledge_base_bucket_arn
      inclusion_prefixes = ["textus-docs/"]
    }
  }

  # Hierarchical chunking: embed precise child chunks for matching, but return
  # the whole article (parent) as context. TextUs docs top out at ~2k tokens, so
  # a 4096-token parent holds every blog whole (one parent per doc) while 512-token
  # children keep short articles coherent yet split the longer ones for precision.
  # Titan Text Embeddings v2 caps embedded (child) chunks at 8192 tokens; parents
  # aren't embedded so they're only bound by the metadata-size limit (~8k combined).
  vector_ingestion_configuration {
    chunking_configuration {
      chunking_strategy = "HIERARCHICAL"
      hierarchical_chunking_configuration {
        overlap_tokens = 100
        level_configuration {
          max_tokens = 4096 # parent — returned as context, not embedded
        }
        level_configuration {
          max_tokens = 512 # child — embedded for retrieval
        }
      }
    }
  }
}
