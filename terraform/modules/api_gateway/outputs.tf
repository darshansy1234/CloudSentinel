output "api_endpoint" {
  description = "CloudSentinel API endpoint"
  value       = aws_apigatewayv2_api.cloudsentinel.api_endpoint
}

output "api_id" {
  description = "CloudSentinel API Gateway ID"
  value       = aws_apigatewayv2_api.cloudsentinel.id
}