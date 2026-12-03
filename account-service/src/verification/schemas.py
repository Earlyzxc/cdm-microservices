import uuid
from pydantic import BaseModel, Field, ConfigDict, field_validator

class VerificationOut(BaseModel):

    id: uuid.UUID
    status: str
    reject_reason: str | None
    model_config = ConfigDict(from_attributes=True)

class VerificationStatusOut(BaseModel):

    id_verified: bool
    latest_status: str | None
    reject_reason: str | None
    attempts_left: int