bucket         = "textus-lead-qual-tfstate"
key            = "envs/prod/terraform.tfstate"
region         = "us-east-1"
encrypt        = true
dynamodb_table = "terraform-state-lock"
