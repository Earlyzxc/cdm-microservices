import uuid, asyncio
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, File, Form, UploadFile, Query, Depends

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.core.auth import CurrentUser, get_current_user
from src.core.db import get_db
from src.listing.exceptions import ListingNotFoundError, ForbiddenError 
from src.listing.dependencies import get_image_store, read_images, listing_form
from src.listing.images import normalize_image
from src.listing.models import Listing
from src.listing.mappers import to_details, to_owner
from src.listing.schemas import ListingsOut, ListingOut, ListingOwnerOut, ListingCreate
from src.listing.services import create_listing, list_active
from src.listing.storage import ImageStore
from src.moderation.services import moderate_listing 

router = APIRouter()

@router.post("", response_model=ListingOwnerOut, status_code=202)
async def create_listing_route(
    background: BackgroundTasks,
    data: Annotated[ListingCreate, Depends(listing_form)],
    images: Annotated[list[UploadFile], File()],
    session: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[CurrentUser, Depends(get_current_user)],
    store: Annotated[ImageStore, Depends(get_image_store)],
):
    if not user.id_verified:
        raise ForbiddenError("Verify your student ID before posting")

    raw = await read_images(images)
    processed = [await asyncio.to_thread(normalize_image, b) for b in raw]

    listing = await create_listing(session, store, user.id, data.model_dump(), processed)

    background.add_task(moderate_listing, listing.id)
    
    return to_owner(listing, store)

@router.get("", response_model=ListingsOut)
async def feed(session: AsyncSession = Depends(get_db), store: ImageStore = Depends(get_image_store), limit: int = Query(20, ge=1, le=50), cursor: str | None = None):
    return await list_active(session, store, limit, cursor)

@router.get("/my-listings", response_model=list[ListingOwnerOut])
async def my_listings(
    session: AsyncSession = Depends(get_db),
    store: ImageStore = Depends(get_image_store),
    user: CurrentUser = Depends(get_current_user)
):
    rows = await session.scalars(
        select(Listing)
        .where(Listing.seller_id == user.id)
        .order_by(Listing.created_at.desc())
        .options(selectinload(Listing.media))
    )
    return [to_owner(r, store) for r in rows]

@router.get("/{listing_id}", response_model=ListingOut)
async def listing_detail(
    listing_id: uuid.UUID,
    session: AsyncSession = Depends(get_db),
    store: ImageStore = Depends(get_image_store),
):
    listing = await session.scalar(
        select(Listing)
        .where(Listing.id == listing_id, Listing.status == "active")
        .options(selectinload(Listing.media))
    )
    if listing is None:
        raise ListingNotFoundError()
    
    return to_details(listing, store)