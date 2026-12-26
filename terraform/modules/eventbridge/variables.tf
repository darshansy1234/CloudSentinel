variable "project_name" {
  type = string
}

variable "environment" {
  type = string
}

variable "lambda_function_arn" {
  description = "Incident processor Lambda ARN"
  type        = string
}

variable "lambda_function_name" {
  description = "Incident processor Lambda name"
  type        = string
}

variable "tags" {
  type    = map(string)
  default = {}
}