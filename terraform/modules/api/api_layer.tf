# API Runtime Lambda Layer — FastAPI + Mangum + Pydantic + urllib3.
# Re-run scripts/build-api-layer.sh when the api-runtime group in pyproject.toml changes.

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
