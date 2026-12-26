resource "aws_dynamodb_table" "incidents" {
  name         = "${var.project_name}-${var.environment}-incidents"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "incident_id"

  attribute {
    name = "incident_id"
    type = "S"
  }

  tags = var.tags
}

resource "aws_dynamodb_table" "approvals" {
  name         = "${var.project_name}-${var.environment}-approvals"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "approval_id"

  attribute {
    name = "approval_id"
    type = "S"
  }

  attribute {
    name = "approval_status"
    type = "S"
  }

  attribute {
    name = "created_at"
    type = "S"
  }

  attribute {
    name = "incident_id"
    type = "S"
  }

  global_secondary_index {
    name            = "status-index"
    projection_type = "ALL"

    key_schema {
      attribute_name = "approval_status"
      key_type       = "HASH"
    }

    key_schema {
      attribute_name = "created_at"
      key_type       = "RANGE"
    }
  }

  global_secondary_index {
    name            = "incident-id-index"
    projection_type = "ALL"

    key_schema {
      attribute_name = "incident_id"
      key_type       = "HASH"
    }

    key_schema {
      attribute_name = "created_at"
      key_type       = "RANGE"
    }
  }

  tags = var.tags
}

resource "aws_dynamodb_table" "approval_audit" {
  name         = "${var.project_name}-${var.environment}-approval-audit"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "approval_id"
  range_key    = "audit_timestamp"

  attribute {
    name = "approval_id"
    type = "S"
  }

  attribute {
    name = "audit_timestamp"
    type = "S"
  }

  tags = var.tags
}