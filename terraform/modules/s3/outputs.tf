output "bucket_name" {
  description = "CloudSentinel evidence bucket name"
  value       = aws_s3_bucket.evidence.bucket
}

output "bucket_arn" {
  description = "CloudSentinel evidence bucket ARN"
  value       = aws_s3_bucket.evidence.arn
}