variable "project_name" {
  description = "CloudSentinel project name"
  type        = string
}

variable "environment" {
  description = "CloudSentinel environment"
  type        = string
}

variable "table_arn" {
  description = "DynamoDB incident table ARN"
  type        = string
}

variable "approval_table_arn" {
  description = "DynamoDB approval table ARN"
  type        = string
}

variable "approval_audit_table_arn" {
  description = "DynamoDB approval audit table ARN"
  type        = string
}

variable "bucket_arn" {
  description = "S3 evidence bucket ARN"
  type        = string
}

variable "sns_topic_arn" {
  description = "SNS incident alerts topic ARN"
  type        = string
}

variable "tags" {
  description = "Common resource tags"
  type        = map(string)
  default     = {}
}

variable "sqs_queue_arn" {
  description = "SQS incident queue ARN"
  type        = string
}