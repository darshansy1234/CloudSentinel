output "function_name" {
  description = "Lambda function name"
  value       = aws_lambda_function.incident_processor.function_name
}

output "function_arn" {
  description = "Lambda function ARN"
  value       = aws_lambda_function.incident_processor.arn
}
