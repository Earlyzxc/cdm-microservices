import re
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Literal
from decimal import Decimal

class ListingCreate(BaseModel):
    title: str = Field(min_length=5, max_length=80)
    description: str | None = Field(default=None, max_length=1000)
    price: Decimal = Field(ge=0, le=1_000_000, max_digits=10, decimal_places=2)
    category: str = Field(min_length=1, max_length=30, pattern=r"^[a-z0-9_-]+$")
    condition: Literal["new", "like_new", "good", "fair"]
    model_config = ConfigDict(extra="forbid")

    @field_validator("title", mode="before")
    @classmethod
    def clean_title(cls, v):
        if not isinstance(v, str):
            return v
        v = " ".join(v.split())
        if not v.isprintable():
            raise ValueError("Title contains invalid characters")
        return v

    @field_validator("description", mode="before")
    @classmethod
    def clean_description(cls, v):
        if not isinstance(v,str):
            return v
        if "\x00" in v:
            raise ValueError("Description contains invalid characters")
        v = re.sub(r"\n{3,}", "\n\n", v.strip())
        return v or None