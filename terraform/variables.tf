
variable "aws_region" {
  description = "AWS region for CloudSentinel"
  type        = string
  default     = "ap-south-1"
}

variable "project_name" {
  description = "CloudSentinel project name"
  type        = string
  default     = "cloudsentinel"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "dev"
}
variable "alert_email" {
  description = "Email address for CloudSentinel incident alerts"
  type        = string
  default     = ""
}
