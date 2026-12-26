resource "aws_sns_topic" "incident_alerts" {
  name = "${var.project_name}-${var.environment}-incident-alerts"

  tags = var.tags
}

resource "aws_sns_topic_subscription" "email_alerts" {
  count     = var.alert_email == "" ? 0 : 1
  topic_arn = aws_sns_topic.incident_alerts.arn
  protocol  = "email"
  endpoint  = var.alert_email
}