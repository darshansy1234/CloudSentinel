
resource "aws_sqs_queue" "incident_dlq" {
  name                      = "${var.project_name}-${var.environment}-incident-dlq"
  message_retention_seconds = 1209600

  sqs_managed_sse_enabled = true

  tags = var.tags
}

resource "aws_sqs_queue" "incident_queue" {
  name                       = "${var.project_name}-${var.environment}-incident-queue"
  visibility_timeout_seconds = 90
  message_retention_seconds  = 345600

  sqs_managed_sse_enabled = true

  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.incident_dlq.arn
    maxReceiveCount     = 3
  })

  tags = var.tags
}
