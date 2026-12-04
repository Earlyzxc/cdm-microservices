import asyncio, logging, uuid
from datetime import datetime, timezone

from sqlalchemy import select, update
from sqlalchemy.orm import selectinload

from src.core.config import settings
from src.core.db import SessionLocal
from src.listing.models import Listing
from src.moderation.checks import get_checks
from src.moderation.decide import ImageResult, decide_listing, rate_image
from src.moderation.images import normalize_image
from src.moderation.storage import get_moderation_store  

logger = logging.getLogger(__name__)

async def _check_image(store, data_key: str) -> ImageResult:
    data = await store.get(data_key)
    results = [await asyncio.to_thread(check.run, data) for check in get_checks()]
    return rate_image(results, settings.human_review_enabled)

async def moderate_listing(listing_id: uuid.UUID) -> None:
    store = get_moderation_store()

    async with SessionLocal() as session:
        listing = await session.scalar(
            select(Listing)
            .where(Listing.id == listing_id)
            .options(selectinload(Listing.media))
        )
        if listing is None or listing.status != "pending":
            return                                   

        media = list(listing.media)
        if not media:
            return

        # 1. Run the checks. Infrastructure failures leave the listing pending (the sweep retries). They must never turn into rejections.
        try:
            outcomes = [await _check_image(store, m.storage_key) for m in media]
        except Exception:
            logger.exception("moderation checks failed for listing %s", listing_id)
            return

        new_status, reason = decide_listing(outcomes)
        now = datetime.now(timezone.utc)

        # 2. Approved: copy the images to the public bucket BEFORE committing. A crash here leaves the listing pending and the copy is safe to repeat.
        if new_status == "active":
            try:
                for m in media:
                    await store.promote(m.storage_key)
            except Exception:
                logger.exception("promote failed for listing %s", listing_id)
                return

        # 3. One transaction. The WHERE status='pending' guard means only one run can decide a listing, even if the job runs twice.
        claimed = await session.scalar(
            update(Listing)
            .where(Listing.id == listing_id, Listing.status == "pending")
            .values(
                status=new_status,
                reject_reason=reason,
                reviewed_at=now,
                posted_at=now if new_status == "active" else None,
            )
            .returning(Listing.id)
        )
        if claimed is None:
            await session.rollback()
            return

        for m, o in zip(media, outcomes):
            m.moderation_status = o.status
            m.moderation_score = o.score
            m.moderation_details = o.details
            m.reviewed_by = "system"
            m.reviewed_at = now
            m.review_note = o.reason
        await session.commit()

        # 4. Only after the commit: tidy up and notify.
        if new_status == "active":
            for m in media:
                try:
                    await store.discard(m.storage_key)    # best effort, lifecycle rule is the backstop
                except Exception:
                    logger.warning("could not discard %s", m.storage_key)

        failed_positions = [m.position + 1 for m, o in zip(media, outcomes) if o.status == "rejected"]