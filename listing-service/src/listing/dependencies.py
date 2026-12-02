from pathlib import Path
from src.listing.storage import ImageStore, B2ImageStore, LocalDiskStore
from src.core.config import settings
from functools import lru_cache

@lru_cache
def get_image_store() -> ImageStore:
    if settings.use_local_storage:
        return LocalDiskStore(Path(settings.local_storage_root), settings.local_storage_base_url)
    return B2ImageStore()
