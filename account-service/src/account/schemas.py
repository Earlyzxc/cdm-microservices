import uuid
from pydantic import BaseModel, Field, ConfigDict, field_validator, StringConstraints

from typing import Annotated

Username = Annotated[
    str,
    StringConstraints(strip_whitespace=True, to_lower=True, min_length=3, max_length=30, pattern=r"^[a-z0-9_]+$"),
]

class UsernameAvailability(BaseModel):
    available: bool

class UserRegister(BaseModel):
    username: str = Field(min_length=3, max_length=20, pattern=r"^[a-z0-9]+(_[a-z0-9]+)?$")
    password: str = Field(min_length=8, max_length=64)
    phone_number: str = Field(pattern=r"^\+639[0-9]{9}$")

    @field_validator("username", mode="before")
    @classmethod
    def normalize_username(cls,v):
        return v.strip().lower() if isinstance(v, str) else v

    @field_validator("phone_number", mode="before")
    @classmethod
    def normalize_phone_number(cls,v):
        if isinstance(v, str):
            v = v.replace(" ", "").replace("-","")
        return v

class UserLogin(BaseModel):
    username: str = Field(min_length=3, max_length=20)
    password: str = Field(min_length=1, max_length=64)

    @field_validator("username", mode="before")
    @classmethod
    def normalize_username(cls, v):
        return v.strip().lower() if isinstance(v, str) else v
    
class UserOut(BaseModel):
    id: uuid.UUID
    username: str
    verification_level: str
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=1, max_length=200)