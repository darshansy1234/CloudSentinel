output "aws_region" {
  description = "AWS region used by CloudSentinel"
  value       = var.aws_region
}

output "project_name" {
  description = "CloudSentinel project name"
  value       = local.name_prefix
}

output "environment" {
  description = "Deployment environment"
  value       = var.environment
}

output "lambda_execution_role_arn" {
  description = "Lambda execution role ARN"
  value       = module.iam.lambda_execution_role_arn
}

output "lambda_execution_role_name" {
  description = "Lambda execution role name"
  value       = module.iam.lambda_execution_role_name
}
output "dynamodb_table_name" {
  description = "CloudSentinel incident history table name"
  value       = module.dynamodb.table_name
}

output "dynamodb_table_arn" {
  description = "CloudSentinel incident history table ARN"
  value       = module.dynamodb.table_arn
}
output "s3_evidence_bucket_name" {
  description = "CloudSentinel evidence S3 bucket name"
  value       = module.s3.bucket_name
}

output "s3_evidence_bucket_arn" {
  description = "CloudSentinel evidence S3 bucket ARN"
  value       = module.s3.bucket_arn
}
output "sqs_incident_queue_url" {
  description = "CloudSentinel incident queue URL"
  value       = module.sqs.queue_url
}

output "sqs_dlq_url" {
  description = "CloudSentinel dead letter queue URL"
  value       = module.sqs.dlq_url
}
output "sns_topic_arn" {
  description = "CloudSentinel incident alerts SNS topic ARN"
  value       = module.sns.topic_arn
}

output "sns_topic_name" {
  description = "CloudSentinel incident alerts SNS topic name"
  value       = module.sns.topic_name
}
output "eventbridge_rule_arn" {
  description = "CloudSentinel EventBridge incident rule ARN"
  value       = module.eventbridge.event_rule_arn
}

output "eventbridge_rule_name" {
  description = "CloudSentinel EventBridge incident rule name"
  value       = module.eventbridge.event_rule_name
}
output "api_gateway_endpoint" {
  description = "CloudSentinel API Gateway endpoint"
  value       = module.api_gateway.api_endpoint
}

output "api_gateway_id" {
  description = "CloudSentinel API Gateway ID"
  value       = module.api_gateway.api_id
}