variable "project_name" {
  description = "CloudSentinel project name"
  type        = string
}

variable "environment" {
  description = "CloudSentinel environment"
  type        = string
}

variable "tags" {
  description = "Common resource tags"
  type        = map(string)
  default     = {}
}