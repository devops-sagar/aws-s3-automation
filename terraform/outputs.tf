output "bucket_name" {
  description = "S3 bucket name"
  value       = aws_s3_bucket.automation.bucket
}

output "bucket_arn" {
  description = "S3 bucket ARN"
  value       = aws_s3_bucket.automation.arn
}

output "bucket_domain_name" {
  description = "Regional S3 bucket domain name"
  value       = aws_s3_bucket.automation.bucket_regional_domain_name
}

output "aws_region" {
  description = "Configured AWS region"
  value       = var.aws_region
}

output "environment" {
  description = "Deployment environment"
  value       = var.environment
}