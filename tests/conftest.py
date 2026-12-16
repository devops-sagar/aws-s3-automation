import os

os.environ["APP_ENV"] = "dev"
os.environ["AWS_REGION"] = "us-east-2"
os.environ["S3_BUCKET_NAME"] = "mock-test-bucket"
os.environ["LOG_LEVEL"] = "INFO"
os.environ["AWS_EC2_METADATA_DISABLED"] = "true"