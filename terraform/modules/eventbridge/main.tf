resource "aws_cloudwatch_event_rule" "incident_rule" {
  name        = "${var.project_name}-${var.environment}-incident-rule"
  description = "Detect CloudSentinel incident events"

  event_pattern = jsonencode({
    source = ["cloudsentinel.incidents"]
  })

  tags = var.tags
}

resource "aws_cloudwatch_event_target" "lambda_target" {
  rule      = aws_cloudwatch_event_rule.incident_rule.name
  target_id = "IncidentProcessorLambda"
  arn       = var.lambda_function_arn
}

resource "aws_lambda_permission" "allow_eventbridge" {
  statement_id  = "AllowEventBridgeInvoke"
  action        = "lambda:InvokeFunction"
  function_name = var.lambda_function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.incident_rule.arn
}