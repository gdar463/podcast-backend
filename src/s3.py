from typing import Annotated

import boto3
from botocore.client import ClientError
from fastapi import Depends
from types_boto3_s3 import S3Client

from config import config


def get_s3_client() -> S3Client:
    return boto3.client(
        service_name="s3",
        endpoint_url=config.S3_ENDPOINT_URL,
        aws_access_key_id=config.S3_ACCESS_KEY_ID,
        aws_secret_access_key=config.S3_SECRET_ACCESS_KEY,
        region_name=config.S3_REGION_NAME,
    )


S3Session = Annotated[S3Client, Depends(get_s3_client, scope="lifespan")]


def has_object(s3: S3Client, bucket: str, key: str) -> bool:
    failed = False
    try:
        s3.head_object(Bucket=bucket, Key=key)
    except ClientError as e:
        if e.response["Error"]["Code"] == "404":
            failed = True
        else:
            raise
    return not failed
