import os
import logging
from pathlib import Path
from dotenv import dotenv_values

BASE_DIR = Path(__file__).resolve().parent

ENVIRONMENT = os.getenv("APP_ENV", "dev").strip().lower()

VALID_ENVIRONMENTS = {"dev", "qa", "stage", "prod"}

if ENVIRONMENT not in VALID_ENVIRONMENTS:
    raise ValueError(
        f"Unsupported environment: {ENVIRONMENT}"
    )

ENV_FILE = BASE_DIR / "config" / f".env.{ENVIRONMENT}"

config = dotenv_values(ENV_FILE) if ENV_FILE.is_file() else {}


def get_setting(name, default=""):
    value = os.getenv(name, config.get(name, default))
    return (value or "").strip()


REGION = get_setting("AWS_REGION")

BUCKET_NAME = get_setting("S3_BUCKET_NAME")

LOG_LEVEL = get_setting("LOG_LEVEL", "INFO").upper()

if not REGION:
    raise ValueError("AWS_REGION is missing")

if not BUCKET_NAME:
    raise ValueError(
        f"S3_BUCKET_NAME is missing for {ENVIRONMENT}"
    )

if LOG_LEVEL not in {
    "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"
}:
    raise ValueError("Invalid LOG_LEVEL")


if __name__ == "__main__":
    print(f"Environment : {ENVIRONMENT}")
    print(f"AWS Region  : {REGION}")
    print(f"S3 Bucket   : {BUCKET_NAME}")
    print(f"Log Level   : {LOG_LEVEL}")