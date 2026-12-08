import uuid
from datetime import datetime

from decimal import Decimal

from sqlalchemy import Numeric, func, Index, SmallInteger, CheckConstraint, UniqueConstraint, ForeignKey, DateTime, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB

from src.core.base import Base

class ListingMedia(Base):
    __tablename__ = "listing_media"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    listing_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("listings.id", ondelete="CASCADE"))
    storage_key: Mapped[str] = mapped_column(Text, unique=True)
    position: Mapped[int] = mapped_column(SmallInteger)
    moderation_status: Mapped[str] = mapped_column(String(16), server_default="needs_review")
    moderation_score: Mapped[float | None] = mapped_column()
    moderation_details: Mapped[dict | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())    
    listing: Mapped["Listing"] = relationship(back_populates="media")
    reviewed_by: Mapped[str | None] = mapped_column(String(16))   # "system" for now
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    review_note: Mapped[str | None] = mapped_column(String(200))

    __table_args__= (
        CheckConstraint("position BETWEEN 0 and 4", name="position_range"),
        CheckConstraint("moderation_status IN ('approved', 'rejected', 'needs_review')", name="moderation_status_valid"),
        CheckConstraint("reviewed_by IS NULL OR reviewed_by IN ('system')", name="reviewed_by_valid"),
        CheckConstraint("moderation_status = 'needs_review' OR reviewed_at IS NOT NULL", name="decided_has_reviewed_at"),
        CheckConstraint("moderation_score IS NULL OR moderation_score BETWEEN 0 AND 1", name="moderation_score_range"),
        UniqueConstraint("listing_id", "position", name="uq_listing_media_position")
    )

class Listing(Base):
    __tablename__ = "listings"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, server_default=text("gen_random_uuid()")
    )
    seller_id: Mapped[uuid.UUID] = mapped_column(index=True)
    seller_name: Mapped[str | None] = mapped_column(String(20))
    title: Mapped[str] = mapped_column(String(80))
    description: Mapped[str | None] = mapped_column(Text)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    category: Mapped[str] = mapped_column(ForeignKey("categories.slug"), index=True)
    condition: Mapped[str] = mapped_column(String(16))
    status: Mapped[str] = mapped_column(String(16), server_default="pending")
    reject_reason: Mapped[str | None] = mapped_column(String(32))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    posted_at: Mapped[datetime | None] = mapped_column( DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    media: Mapped[list[ListingMedia]] = relationship(back_populates="listing", cascade="all, delete-orphan", passive_deletes=True, order_by="ListingMedia.position",)

    __table_args__ = (
        CheckConstraint("char_length(title) BETWEEN 5 AND 80", name="title_length"),
        CheckConstraint("description IS NULL OR char_length(description) <= 1000", name="description_length"),
        CheckConstraint("price >=0 AND price <= 1000000", name="price_range"),
        CheckConstraint("condition IN ('new', 'like_new', 'good', 'fair')", name="condition_valid"),
        CheckConstraint("status IN ('pending', 'active', 'rejected', 'sold', 'removed')", name="status_valid"),
        CheckConstraint("status <> 'active' OR posted_at IS NOT NULL", name="active_has_posted_at"),
        CheckConstraint("status <> 'rejected' OR reject_reason IS NOT NULL", name="rejected_has_reason"),
        CheckConstraint("status NOT IN ('active', 'rejected') OR reviewed_at IS NOT NULL", name="decided_has_reviewed_at"),
        Index("ix_listings_status_posted_at", "status", "posted_at")
    )

class Category(Base):
    __tablename__ = "categories"

    slug: Mapped[str] = mapped_column(String(30), primary_key=True)   # "uniforms"
    name: Mapped[str] = mapped_column(String(40))                      # "Uniforms"
    sort_order: Mapped[int] = mapped_column(SmallInteger, server_default=text("0"))
    is_active: Mapped[bool] = mapped_column(server_default=text("true"))

