from fastapi import APIRouter, Depends, status, Form, File, UploadFile

from sqlalchemy.ext.asyncio import AsyncSession

from src.account.models import User
from src.account.dependencies import get_current_user
from src.core.db import get_db
from src.verification.dependencies import get_face_matcher, read_image, get_student_number_extractor
from src.verification.extractor import StudentNumberExtractor
from src.verification.matcher import FaceMatcher
from src.verification.service import submit_id_verification, get_verification_status
from src.verification.schemas import VerificationResponse, VerificationStatusResponse
router = APIRouter()

@router.post("/id", response_model=VerificationResponse, status_code=status.HTTP_200_OK)
async def submit_id(
    id_image: UploadFile = File(...),
    selfie: UploadFile = File(...),
    session: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
    matcher: FaceMatcher = Depends(get_face_matcher),
    extractor: StudentNumberExtractor = Depends(get_student_number_extractor)
):
    id_bytes = await read_image(id_image)
    selfie_bytes = await read_image(selfie)

    return await submit_id_verification( session, user, id_bytes, selfie_bytes, matcher, extractor)

@router.get("/status", response_model=VerificationStatusResponse)
async def verification_status(session: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    return await get_verification_status(session,user)