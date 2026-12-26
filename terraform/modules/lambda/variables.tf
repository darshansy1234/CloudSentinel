
variable "function_name" {
  description = "CloudSentinel Lambda function name"
  type        = string
}

variable "execution_role_arn" {
  description = "Lambda execution role ARN"
  type        = string
}

variable "package_path" {
  description = "Path to Lambda deployment ZIP"
  type        = string
}

variable "table_name" {
  description = "DynamoDB incident table name"
  type        = string
}

variable "approval_table_name" {
  description = "DynamoDB approval requests table name"
  type        = string
}

variable "approval_audit_table_name" {
  description = "DynamoDB approval audit table name"
  type        = string
}

variable "bucket_name" {
  description = "S3 evidence bucket name"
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
  description = "SQS incident queue ARN for Lambda event processing"
  type        = string
}

variable "sqs_queue_url" {
  description = "SQS incident queue URL"
  type        = string
}
