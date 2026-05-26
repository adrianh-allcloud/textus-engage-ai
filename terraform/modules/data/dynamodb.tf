###############################################################################
# DynamoDB tables
#
# 1. LeadProfiles   — PK=lead_id  | GSI: status-index (status + updated_at)
# 2. Messages       — PK=lead_id, SK=timestamp
# 3. Sessions       — PK=session_id | GSI: lead-index (lead_id) | TTL=ttl
# 4. DecisionLogs   — PK=lead_id, SK=timestamp | PITR enabled
# 5. Idempotency    — PK=id | TTL=expiration (used by Lambda Powertools)
###############################################################################

# --- 1. LeadProfiles ---
#
# Primary key is lead_id (phone number in E.164 format, per ADR-001 Decision 1).
# HubSpot Contact ID (vid) is stored as a separate field for cross-reference.
# GSI status-index: query leads by qualification status (MQL, SQL, SAL).
resource "aws_dynamodb_table" "lead_profiles" {
  name         = "${var.project_name}-lead-profiles"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "lead_id"

  attribute {
    name = "lead_id"
    type = "S"
  }

  attribute {
    name = "status"
    type = "S"
  }

  attribute {
    name = "updated_at"
    type = "S"
  }

  global_secondary_index {
    name            = "status-index"
    projection_type = "ALL"

    key_schema {
      attribute_name = "status"
      key_type       = "HASH"
    }

    key_schema {
      attribute_name = "updated_at"
      key_type       = "RANGE"
    }
  }

  server_side_encryption {
    enabled     = true
    kms_key_arn = var.kms_key_arn
  }
}

# --- 2. Messages ---
#
# PK is (lead_id, message_id) — `message_id` is an opaque UUID4 generated
# at row creation, distinct from `textus_message_id` (TextUs's external
# id). The range key is stable across attribute updates. The mutable
# "event time" lives in `timestamp` (sort key of the lead-timestamp-index
# GSI), which the dispatcher overwrites at send time for outbound rows.
resource "aws_dynamodb_table" "messages" {
  name         = "${var.project_name}-messages"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "lead_id"
  range_key    = "message_id"

  stream_enabled   = true
  stream_view_type = "NEW_AND_OLD_IMAGES"

  attribute {
    name = "lead_id"
    type = "S"
  }

  attribute {
    name = "message_id"
    type = "S"
  }

  attribute {
    name = "timestamp"
    type = "S"
  }

  attribute {
    name = "status"
    type = "S"
  }

  attribute {
    name = "textus_message_id"
    type = "S"
  }

  # Time-ordered conversation view for the agent.
  # `timestamp` is mutable; GSI sort-key updates re-sort the entry.
  global_secondary_index {
    name            = "lead-timestamp-index"
    projection_type = "ALL"

    key_schema {
      attribute_name = "lead_id"
      key_type       = "HASH"
    }

    key_schema {
      attribute_name = "timestamp"
      key_type       = "RANGE"
    }
  }

  # Scheduler-poller queue: rows currently scheduled, sorted by their
  # planned-send time (which lives in `timestamp` for status=scheduled).
  # The dispatcher updates status + timestamp atomically when sending,
  # so the row leaves this index's (scheduled, *) partition cleanly.
  global_secondary_index {
    name            = "scheduled-send-index"
    projection_type = "KEYS_ONLY"

    key_schema {
      attribute_name = "status"
      key_type       = "HASH"
    }

    key_schema {
      attribute_name = "timestamp"
      key_type       = "RANGE"
    }
  }

  # Lookup by TextUs message id — used by ingest_sms to reconcile delivery
  # webhooks back to the originating outbound row written by the dispatcher.
  # Sparse index: only rows with textus_message_id set appear here.
  global_secondary_index {
    name            = "textus-message-id-index"
    projection_type = "KEYS_ONLY"

    key_schema {
      attribute_name = "textus_message_id"
      key_type       = "HASH"
    }
  }

  server_side_encryption {
    enabled     = true
    kms_key_arn = var.kms_key_arn
  }
}

# --- 3. Sessions ---
resource "aws_dynamodb_table" "sessions" {
  name         = "${var.project_name}-sessions"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "session_id"

  attribute {
    name = "session_id"
    type = "S"
  }

  attribute {
    name = "lead_id"
    type = "S"
  }

  global_secondary_index {
    name            = "lead-index"
    projection_type = "ALL"

    key_schema {
      attribute_name = "lead_id"
      key_type       = "HASH"
    }
  }

  ttl {
    attribute_name = "ttl"
    enabled        = true
  }

  server_side_encryption {
    enabled     = true
    kms_key_arn = var.kms_key_arn
  }
}

# --- 4. DecisionLogs (audit trail — PITR enabled) ---
resource "aws_dynamodb_table" "decision_logs" {
  name         = "${var.project_name}-decision-logs"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "lead_id"
  range_key    = "timestamp"

  attribute {
    name = "lead_id"
    type = "S"
  }

  attribute {
    name = "timestamp"
    type = "S"
  }

  point_in_time_recovery {
    enabled = true
  }

  server_side_encryption {
    enabled     = true
    kms_key_arn = var.kms_key_arn
  }
}

# --- 5. Idempotency (used by Lambda Powertools for webhook deduplication) ---
resource "aws_dynamodb_table" "idempotency" {
  name         = "${var.project_name}-idempotency"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "id"

  attribute {
    name = "id"
    type = "S"
  }

  ttl {
    attribute_name = "expiration"
    enabled        = true
  }

  server_side_encryption {
    enabled     = true
    kms_key_arn = var.kms_key_arn
  }
}
