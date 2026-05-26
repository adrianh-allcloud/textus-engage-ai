###############################################################################
# API Runtime Lambda Layer — FastAPI + Mangum + Pydantic + urllib3.
#
# Build pipeline:
#   1. Out-of-band: `scripts/build-api-layer.sh` produces
#      `terraform/.terraform/api-runtime-layer.zip`.
#   2. This resource publishes the zip as a new layer version.
#   3. api.tf adds `local.api_runtime_layer_arn` to the api
#      Lambda's `layers` input.
#
# IMPORTANT: re-run scripts/build-api-layer.sh whenever the api-runtime
# group in pyproject.toml changes. The source_code_hash on
# filebase64sha256() causes terraform plan to detect the new zip and
# publish a new layer version.
###############################################################################

locals {
  api_layer_zip = "${path.root}/.terraform/api-runtime-layer.zip"
}

resource "aws_lambda_layer_version" "api_runtime" {
  filename            = local.api_layer_zip
  source_code_hash    = filebase64sha256(local.api_layer_zip)
  layer_name          = "${var.project_name}-api-runtime"
  description         = "FastAPI, Mangum, Pydantic, urllib3 for the api Lambda"
  compatible_runtimes = ["python3.12"]
}

locals {
  api_runtime_layer_arn = aws_lambda_layer_version.api_runtime.arn
}
