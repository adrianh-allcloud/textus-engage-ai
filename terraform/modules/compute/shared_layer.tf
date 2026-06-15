# Shared Lambda Layer — lib/schemas pynamodb models.
# Re-run scripts/build-shared-layer.sh when lib/schemas or the pynamodb pin changes.

locals {
  shared_layer_zip = "${path.root}/.terraform/shared-schemas-layer.zip"
}

resource "aws_lambda_layer_version" "shared_schemas" {
  filename            = local.shared_layer_zip
  source_code_hash    = filebase64sha256(local.shared_layer_zip)
  layer_name          = "${var.project_name}-shared-schemas"
  description         = "pynamodb models for textus-lead-qualification DynamoDB tables"
  compatible_runtimes = ["python3.12"]
}

locals {
  shared_schemas_layer_arn = aws_lambda_layer_version.shared_schemas.arn
}
