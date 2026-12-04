import asyncio
from pathlib import Path

from typing import Protocol

from src.core.config import settings
from src.core.s3 import make_s3_client

class ImageStore(Protocol):
    async def put(self, key: str, data: bytes, content_type: str) -> None: ...
    async def delete(self, key: str) -> None: ...
    def url(self, key: str) -> str: ...

class LocalDiskStore:
    def __init__(self, root: Path, base_url: str) -> None:
        self.quarantine = (root / "quarantine").resolve()
        self.listings = (root / "listings").resolve()
        self.base_url = base_url.rstrip("/")

    @staticmethod
    def _safe(base: Path, key: str) -> Path:
        path = (base / key).resolve()
        if base not in path.parents:
            raise ValueError("Invalid storage key")
        return path

    async def put(self, key: str, data: bytes, content_type: str) -> None:
        path = self._safe(self.quarantine, key)
        path.parent.mkdir(parents=True, exist_ok=True)
        await asyncio.to_thread(path.write_bytes, data)

    async def delete(self, key: str) -> None:
        await asyncio.to_thread(self._safe(self.quarantine, key).unlink, True)

    def url(self, key: str) -> str:
        return f"{self.base_url}/{key}"

class B2ImageStore:
    """Used by the web API. Cannot read quarantine, delete, or promote."""

    def __init__(self) -> None:
        self._uploader = make_s3_client(settings.b2_uploader_key_id, settings.b2_uploader_application_key)
        self._reader = make_s3_client(settings.b2_reader_key_id, settings.b2_reader_application_key)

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