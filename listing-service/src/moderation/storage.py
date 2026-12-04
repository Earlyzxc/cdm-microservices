# src/moderation/store.py
import asyncio
import shutil

from functools import lru_cache

from pathlib import Path

from typing import Protocol

from botocore.config import Config

from src.core.s3 import make_s3_client
from src.core.config import settings

class ModerationStore(Protocol):
    async def get(self, key: str) -> bytes: ...        # read from quarantine
    async def promote(self, key: str) -> None: ...     # copy quarantine -> listings (safe to repeat)
    async def discard(self, key: str) -> None: ...     # delete from quarantine

class LocalModerationStore:
    """Two folders stand in for the two buckets."""

    def __init__(self, root: Path) -> None:
        self.quarantine = (root / "quarantine").resolve()
        self.listings = (root / "listings").resolve()

    @staticmethod
    def _safe(base: Path, key: str) -> Path:
        path = (base / key).resolve()
        if base not in path.parents:
            raise ValueError("Invalid storage key")
        return path

    async def get(self, key: str) -> bytes:
        return await asyncio.to_thread(self._safe(self.quarantine, key).read_bytes)

    async def promote(self, key: str) -> None:
        src, dst = self._safe(self.quarantine, key), self._safe(self.listings, key)
        dst.parent.mkdir(parents=True, exist_ok=True)
        await asyncio.to_thread(shutil.copyfile, src, dst)

    async def discard(self, key: str) -> None:
        await asyncio.to_thread(self._safe(self.quarantine, key).unlink, missing_ok=True)

class B2ModerationStore:
    """Moderation worker only. Holds the moderator key."""

    def __init__(self) -> None:
        self._s3 = make_s3_client(
            settings.b2_moderator_key_id, settings.b2_moderator_application_key
        )

    async def get(self, key: str) -> bytes:
        obj = await asyncio.to_thread(
            self._s3.get_object, Bucket=settings.b2_bucket_quarantine, Key=key
        )
        return await asyncio.to_thread(obj["Body"].read)

    async def promote(self, key: str) -> None:
        await asyncio.to_thread(
            self._s3.copy_object,
            Bucket=settings.b2_bucket_listings, Key=key,
            CopySource={"Bucket": settings.b2_bucket_quarantine, "Key": key},
        )

    async def discard(self, key: str) -> None:
        await asyncio.to_thread(
            self._s3.delete_object, Bucket=settings.b2_bucket_quarantine, Key=key
        )

@lru_cache
def get_moderation_store() -> ModerationStore:
    if settings.storage_backend == "local":
        return LocalModerationStore(settings.storage_local_dir)
    return B2ModerationStore()