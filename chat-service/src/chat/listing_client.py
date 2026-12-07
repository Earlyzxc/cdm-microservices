import uuid

import httpx
from pydantic import BaseModel

from src.core.config import settings
from src.chat.exceptions import NotFoundError, ServiceUnavailableError 

class ListingInfo(BaseModel):
    id: uuid.UUID
    title: str
    seller_id: uuid.UUID

async def fetch_listing(listing_id: uuid.UUID) -> ListingInfo:
    try:
        async with httpx.AsyncClient(base_url=settings.listing_service_url, timeout=5.0) as client:
            r = await client.get(f"/api/listing/{listing_id}")
            
    except httpx.HTTPError as exc:
        raise ServiceUnavailableError("Listing service is unavailable") from exc

    if r.status_code == 404:
        raise NotFoundError("Listing not found")      # the public route only returns active listings
    
    if r.status_code != 200:
        raise ServiceUnavailableError("Listing service is unavailable")
    
    return ListingInfo.model_validate(r.json())