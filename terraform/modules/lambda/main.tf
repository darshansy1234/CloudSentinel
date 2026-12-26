
resource "aws_lambda_function" "incident_processor" {
  function_name = var.function_name
  description   = "CloudSentinel incident detection and processing engine"

  role    = var.execution_role_arn
  runtime = "python3.12"
  handler = "handler.lambda_handler"

  filename         = var.package_path
  source_code_hash = filebase64sha256(var.package_path)

  timeout     = 15
  memory_size = 128

  environment {
    variables = {
      INCIDENT_TABLE       = var.table_name
      APPROVAL_TABLE       = var.approval_table_name
      APPROVAL_AUDIT_TABLE = var.approval_audit_table_name
      EVIDENCE_BUCKET      = var.bucket_name
      SNS_TOPIC_ARN        = var.sns_topic_arn
      SQS_QUEUE_URL        = var.sqs_queue_url
    }
  }

  tags = var.tags
}

resource "aws_lambda_event_source_mapping" "sqs_incident_trigger" {
  event_source_arn = var.sqs_queue_arn
  function_name    = aws_lambda_function.incident_processor.arn

  batch_size                         = 1
  maximum_batching_window_in_seconds = 0
  enabled                            = true
}
