output "topic_arn" {
  description = "CloudSentinel incident alerts SNS topic ARN"
  value       = aws_sns_topic.incident_alerts.arn
}

output "topic_name" {
  description = "CloudSentinel incident alerts SNS topic name"
  value       = aws_sns_topic.incident_alerts.name
}