import boto3
from botocore.config import Config

from src.core.config import settings

def make_s3_client(key_id: str, app_key: str):
    return boto3.client(
        "s3",
        endpoint_url=settings.b2_endpoint,
        aws_access_key_id=key_id,
        aws_secret_access_key=app_key,
        region_name=settings.b2_region,
        config=Config(signature_version="s3v4"),
    )