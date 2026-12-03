import asyncio
from pathlib import Path
from typing import Protocol

import boto3
from botocore.config import Config
from src.core.config import settings

class ImageStore(Protocol):
    async def put(self, key: str, data: bytes, content_type: str) -> None: ...
    async def delete(self, key: str) -> None: ...
    def url(self, key: str) -> str: ...


class LocalDiskStore:
    def __init__(self, root: Path, base_url: str) -> None:
        self.root = root.resolve()
        self.base_url = base_url.rstrip("/")

    def _path(self, key: str) -> Path:
        path = (self.root / key).resolve()
        if self.root not in path.parents:            # never write outside the folder
            raise ValueError("Invalid storage key")
        return path

    async def put(self, key: str, data: bytes, content_type: str) -> None:
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        await asyncio.to_thread(path.write_bytes, data)

    async def delete(self, key: str) -> None:
        await asyncio.to_thread(self._path(key).unlink, True)   # missing_ok=True

    def url(self, key: str) -> str:
        return f"{self.base_url}/{key}"

def _client(key_id: str, app_key: str):
    return boto3.client(
        endpoint_url=settings.b2_endpoint,
        aws_access_key_id=key_id,
        aws_secret_access_key=app_key,
        region_name=settings.b2_region,
        config=Config(signature_version="s3v4")
    )

class B2ImageStore:
    """Used by the web API. Cannot read quarantine, delete, or promote."""

    def __init__(self) -> None:
        self._uploader = _client(settings.b2_uploader_key_id, settings.b2_uploader_application_key)
        self._reader = _client(settings.b2_reader_key_id, settings.b2_reader_application_key)

    # Upload Image
    async def put(self, key: str, data: bytes, content_type: str) -> None:
        await asyncio.to_thread(
            self._uploader.put_object,
            Bucket=settings.b2_bucket_quarantine, Key=key, Body=data, Content_type=content_type, 
        )
    # Delete Image
    async def delete(self, key: str) -> None:
        await asyncio.to_thread(
            self._uploader.delete_object,
            Bucket=settings.b2_bucket_quarantine, Key=key,
        )

    def url(self, key:str, expires: int = 3600) -> str:
        return self._reader.generate_presigned_url(
            "get_object",
            Params={"Bucket": settings.b2_bucket_listings, "Key": key},
            ExpiresIn=expires
        )

class B2ModerationScore:
    """Used only by the moderation worker."""

    def __init__(self) -> None:
        self._s3 = _client(settings.b2_moderator_key_id, settings.b2_moderator_application_key)

    async def get(self, key: str) -> bytes:
        obj = await asyncio.to_thread(
            self._s3.get_object, Bucket=settings.b2_bucket_quarantine, Key=key
        )
        return await asyncio.to_thread(obj["Body"].read)
    
    async def promote(self, key: str) -> None:
        await asyncio.to_thread(
            self._s3.copy_object,
            Bucket=settings.b2_bucket_listings, Key=key,
            CopySource={"Bucket": settings.b2_bucket_quarantine, "Key": key}
        )

    async def discard(self, key: str) -> None:        # Remove from quarantine
        await asyncio.to_thread(
            self._s3.delete_object, Bucket=settings.b2_bucket_quarantine, Key=key
        )

    def review_url(self, key: str, expires: int = 600) -> str:
        return self._s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": settings.b2_bucket_quarantine, "Key": key},
            ExpiresIn=expires,
        )       