
locals {
  name_prefix = "${var.project_name}-${var.environment}"

  common_tags = {
    Project     = "CloudSentinel"
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

module "iam" {
  source       = "./modules/iam"
  project_name = var.project_name
  environment  = var.environment

  table_arn                = module.dynamodb.table_arn
  approval_table_arn       = module.dynamodb.approval_table_arn
  approval_audit_table_arn = module.dynamodb.approval_audit_table_arn

  bucket_arn    = module.s3.bucket_arn
  sns_topic_arn = module.sns.topic_arn
  sqs_queue_arn = module.sqs.queue_arn

  tags = local.common_tags
}

module "dynamodb" {
  source       = "./modules/dynamodb"
  project_name = var.project_name
  environment  = var.environment
  tags         = local.common_tags
}

module "s3" {
  source       = "./modules/s3"
  project_name = var.project_name
  environment  = var.environment
  tags         = local.common_tags
}

module "sqs" {
  source       = "./modules/sqs"
  project_name = var.project_name
  environment  = var.environment
  tags         = local.common_tags
}

module "sns" {
  source       = "./modules/sns"
  project_name = var.project_name
  environment  = var.environment
  alert_email  = var.alert_email
  tags         = local.common_tags
}

module "lambda" {
  source     = "./modules/lambda"
  depends_on = [module.iam]

  function_name      = "${local.name_prefix}-incident-processor"
  execution_role_arn = module.iam.lambda_execution_role_arn
  package_path       = "${path.root}/../packages/incident-processor.zip"

  table_name                = module.dynamodb.table_name
  approval_table_name       = module.dynamodb.approval_table_name
  approval_audit_table_name = module.dynamodb.approval_audit_table_name

  bucket_name   = module.s3.bucket_name
  sns_topic_arn = module.sns.topic_arn
  sqs_queue_arn = module.sqs.queue_arn
  sqs_queue_url = module.sqs.queue_url

  tags = local.common_tags
}

module "eventbridge" {
  source = "./modules/eventbridge"

  project_name         = var.project_name
  environment          = var.environment
  lambda_function_arn  = module.lambda.function_arn
  lambda_function_name = module.lambda.function_name

  tags = local.common_tags
}

module "api_gateway" {
  source = "./modules/api_gateway"

  project_name         = var.project_name
  environment          = var.environment
  lambda_function_arn  = module.lambda.function_arn
  lambda_function_name = module.lambda.function_name

  tags = local.common_tags
}
