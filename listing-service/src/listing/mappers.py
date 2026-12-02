from src.listing.models import Listing
from src.listing.storage import ImageStore
from src.listing.schemas import ListingMediaOut, ListingSummaryOut, ListingOut, ListingOwnerOut

def _images(listing: Listing, store: ImageStore) -> list[ListingMediaOut]:
    if listing.status != "active":
        return []
    return [
        ListingMediaOut(position=m.position, url=store.url(m.storage_key))
        for m in listing.media
        if m.moderation_status == "active"
    ]
   
def to_summary(listing: Listing, store: ImageStore) -> ListingSummaryOut:
    images = _images(listing, store)

    assert listing.posted_at is not None # If a listing pass system check posted_at can not be null
    
    return ListingSummaryOut(
        id=listing.id,
        title=listing.title,
        price=listing.price,
        category=listing.category,
        condition=listing.condition,
        posted_at=listing.posted_at,
        cover_url=images[0].url
    )

def to_details(listing: Listing, store: ImageStore) -> ListingOut:
    assert listing.posted_at is not None 

    return ListingOut(
        id=listing.id,
        title=listing.title,
        price=listing.price,
        description=listing.description,
        category=listing.category,
        condition=listing.condition,
        posted_at=listing.posted_at,
        images=_images(listing, store)
    )

def to_owner(listing: Listing, store: ImageStore) -> ListingOwnerOut:
    assert listing.posted_at is not None

    return ListingOwnerOut(
        id=listing.id,
        title=listing.title,
        price=listing.price,
        description=listing.description,
        category=listing.category,
        condition=listing.condition,
        status=listing.status,
        reject_reason=listing.reject_reason,
        posted_at=listing.posted_at,
        created_at=listing.created_at,
        images=_images(listing, store)
    )
    

    