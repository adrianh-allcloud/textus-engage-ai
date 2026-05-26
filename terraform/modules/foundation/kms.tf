###############################################################################
# KMS Key for data encryption
###############################################################################

resource "aws_kms_key" "data" {
  description             = "${var.project_name} data encryption key"
  enable_key_rotation     = true
  deletion_window_in_days = 30
}

resource "aws_kms_alias" "data" {
  name          = "alias/${var.project_name}/data-key"
  target_key_id = aws_kms_key.data.key_id
}
