import uuid
from pydantic import BaseModel, Field, ConfigDict, field_validator

class VerificationResponse(BaseModel):

    id: uuid.UUID
    status: str
    reject_reason: str | None
    model_config = ConfigDict(from_attributes=True)

class VerificationStatusResponse(BaseModel):

    id_verified: uuid.UUID
    latest_status: str | None
    reject_reason: str | None
    attempts_left: int