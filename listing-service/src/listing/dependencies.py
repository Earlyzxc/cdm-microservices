from fastapi import UploadFile, Form
from fastapi.exceptions import RequestValidationError

from functools import lru_cache
from typing import Annotated, Literal
from decimal import Decimal
from pydantic import ValidationError

from src.core.config import settings
from src.listing.schemas import ListingCreate
from src.listing.storage import ImageStore, B2ImageStore, LocalDiskStore
from src.listing.exceptions import FileSizeError, FileTypeError, EmptyFileError, BadRequestError

MAX_IMAGES = 5

async def listing_form(
    title: Annotated[str, Form()],
    price: Annotated[Decimal, Form()],
    category: Annotated[str, Form()],
    condition: Annotated[Literal["new", "like_new", "good", "fair"], Form()],
    description: Annotated[str | None, Form()] = None,
) -> ListingCreate:
    try:
        return ListingCreate(
            title=title, price=price, category=category,
            condition=condition, description=description,
        )
    except ValidationError as exc:
        # keep the normal 422 response instead of a 500
        raise RequestValidationError(exc.errors(include_context=False)) from exc
    
async def read_image(file: UploadFile) -> bytes:
    if file.content_type not in settings.allowed_types:
        raise FileTypeError()

    data = await file.read()

    if len(data) > settings.max_image_bytes:
        raise FileSizeError()

    if not data:
        raise EmptyFileError()

    return data

async def read_images(files: list[UploadFile]) -> list[bytes]:
    if not 1 <= len(files) <= MAX_IMAGES:
        raise BadRequestError(f"Upload between 1 and {MAX_IMAGES} images")
    return [await read_image(f) for f in files]

@lru_cache
def get_image_store() -> ImageStore:
    if settings.storage_backend == "local":
        return LocalDiskStore(settings.storage_local_dir, settings.storage_public_base_url)
    return B2ImageStore()