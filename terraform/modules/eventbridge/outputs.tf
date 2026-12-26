output "event_rule_arn" {
  description = "CloudSentinel EventBridge rule ARN"
  value       = aws_cloudwatch_event_rule.incident_rule.arn
}

output "event_rule_name" {
  description = "CloudSentinel EventBridge rule name"
  value       = aws_cloudwatch_event_rule.incident_rule.name
}