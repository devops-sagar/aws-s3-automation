variable "aws_region" {
  description = "AWS region for the infrastructure"
  type        = string
  default     = "us-east-2"
}

variable "bucket_name" {
  description = "Name of the existing S3 bucket"
  type        = string

  validation {
    condition     = startswith(var.bucket_name, "sagar-aws-automation-")
    error_message = "Bucket must use the project naming convention."
  }
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "dev"

  validation {
    condition = contains(
      ["dev", "qa", "stage", "prod"],
      var.environment
    )

    error_message = "Environment must be dev, qa, stage or prod."
  }
}