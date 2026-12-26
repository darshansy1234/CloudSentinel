output "table_name" {
  description = "Incident history DynamoDB table name"
  value       = aws_dynamodb_table.incidents.name
}

output "table_arn" {
  description = "Incident history DynamoDB table ARN"
  value       = aws_dynamodb_table.incidents.arn
}

output "approval_table_name" {
  description = "Approval requests DynamoDB table name"
  value       = aws_dynamodb_table.approvals.name
}

output "approval_table_arn" {
  description = "Approval requests DynamoDB table ARN"
  value       = aws_dynamodb_table.approvals.arn
}

output "approval_audit_table_name" {
  description = "Approval audit DynamoDB table name"
  value       = aws_dynamodb_table.approval_audit.name
}

output "approval_audit_table_arn" {
  description = "Approval audit DynamoDB table ARN"
  value       = aws_dynamodb_table.approval_audit.arn
}