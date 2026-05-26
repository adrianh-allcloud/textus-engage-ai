###############################################################################
# Shared Lambda Layer — lib/schemas pynamodb models + pynamodb runtime.
#
# Build pipeline:
#   1. Out-of-band: `scripts/build-shared-layer.sh` produces
#      `terraform/.terraform/shared-schemas-layer.zip`.
#   2. This resource publishes the zip as a new layer version.
#   3. Each lambda in ingestion.tf / integration.tf adds
#      `local.shared_schemas_layer_arn` to its `layers` input.
#
# IMPORTANT: re-run scripts/build-shared-layer.sh whenever the lib/schemas
# package or pynamodb pin changes. The source_code_hash on filebase64sha256()
# causes terraform plan to detect the new zip and publish a new layer version.
###############################################################################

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
