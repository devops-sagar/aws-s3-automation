import argparse
import hashlib
import logging
from pathlib import Path

import boto3
from botocore.exceptions import ClientError, BotoCoreError
from boto3.exceptions import S3UploadFailedError

from settings import (
    REGION,
    BUCKET_NAME,
    ENVIRONMENT,
    LOG_LEVEL
)

# Create directories
Path("logs").mkdir(exist_ok=True)
logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/s3_manager.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Reduce verbose AWS SDK logging
logging.getLogger("botocore").setLevel(logging.WARNING)
logging.getLogger("boto3").setLevel(logging.WARNING)
logging.getLogger("s3transfer").setLevel(logging.WARNING)

logger.info("Environment: %s", ENVIRONMENT)
logger.info("AWS Region: %s", REGION)
logger.info("S3 Bucket: %s", BUCKET_NAME)

# Initialize S3 client
s3 = boto3.client("s3", region_name=REGION)


def upload_file(file_path):
    file = Path(file_path)

    if not file.is_file():
        raise FileNotFoundError(f"File not found: {file}")

    object_key = f"uploads/{file.name}"

    s3.upload_file(
        str(file),
        BUCKET_NAME,
        object_key
    )

    logger.info("Uploaded: %s", object_key)


def list_objects():
    paginator = s3.get_paginator("list_objects_v2")
    count = 0

    for page in paginator.paginate(Bucket=BUCKET_NAME):
        for obj in page.get("Contents", []):
            print(f"{obj['Key']} - {obj['Size']} bytes")
            count += 1

    logger.info("Total objects: %d", count)


def download_file(object_key):
    name = Path(object_key).name
    if name in {"", ".", ".."} or object_key.endswith("/"):
        raise ValueError("Expected a file key")
    Path("downloads").mkdir(exist_ok=True)
    destination = Path("downloads") / name

    s3.download_file(
        BUCKET_NAME,
        object_key,
        str(destination)
    )

    logger.info("Downloaded: %s", destination)


def calculate_sha256(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def verify_integrity(file_path):
    original = Path(file_path)
    downloaded = Path("downloads") / original.name

    original_hash = calculate_sha256(original)
    downloaded_hash = calculate_sha256(downloaded)

    logger.info("Original: %s", original_hash)
    logger.info("Downloaded: %s", downloaded_hash)

    if original_hash != downloaded_hash:
        raise ValueError("File integrity check failed")

    logger.info("File integrity verified successfully")


def delete_file(object_key):
    confirmation = input(
        f"Delete s3://{BUCKET_NAME}/{object_key}? (yes/no): "
    )

    if confirmation.strip().lower() != "yes":
        logger.info("Deletion cancelled")
        return

    s3.delete_object(
        Bucket=BUCKET_NAME,
        Key=object_key
    )

    logger.info("Delete request successful: %s", object_key)


def main():
    parser = argparse.ArgumentParser(
        description="AWS S3 Automation CLI Tool"
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True
    )

    commands.add_parser("list", help="List S3 objects")

    upload = commands.add_parser("upload", help="Upload file")
    upload.add_argument("file")

    download = commands.add_parser("download", help="Download file")
    download.add_argument("key")

    verify = commands.add_parser("verify", help="Verify integrity")
    verify.add_argument("file")

    delete = commands.add_parser("delete", help="Delete object")
    delete.add_argument("key")

    args = parser.parse_args()

    try:
        if args.command == "list":
            list_objects()

        elif args.command == "upload":
            upload_file(args.file)

        elif args.command == "download":
            download_file(args.key)

        elif args.command == "verify":
            verify_integrity(args.file)

        elif args.command == "delete":
            delete_file(args.key)

    except (
        ClientError,
        BotoCoreError,
        S3UploadFailedError,
        OSError,
        ValueError
    ) as error:
        logger.error("%s", error)
        raise SystemExit(1)


if __name__ == "__main__":
    main()