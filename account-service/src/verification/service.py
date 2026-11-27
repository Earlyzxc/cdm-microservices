import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.account.models import User
from src.core.config import settings

from src.verification.exceptions import FinishError, AlreadyVerifiedError, MatcherUnavailableError, InvalidImageError, NoFaceDetectedError, VerificationAttemptsExceededError, StudentNumberNotFoundError
from src.verification.matcher import FaceMatcher
from src.verification.models import UserVerification
from src.verification.extractor import StudentNumberExtractor

async def enforce_verification_attempt_limit(session: AsyncSession, user_id: uuid.UUID):
    since = datetime.now(timezone.utc) - timedelta(hours=24)
    attempts = await session.scalar(
        select(func.count()).select_from(UserVerification).where(
            UserVerification.user_id == user_id,
            UserVerification.created_at >= since,
            or_(
                UserVerification.reject_reason.is_(None),
                UserVerification.reject_reason != "provider_error"
            )
        )
    )
    return attempts or 0

async def _finish(
        session: AsyncSession,
        verification_id: uuid.UUID,
        status: str,
        match_score: float | None,
        reject_reason: str | None,
) -> UserVerification:
    verification = await session.get(
        UserVerification, verification_id, populate_existing=True
    )
    if verification is None:
        raise FinishError()
    
    verification.status = status
    verification.match_score = match_score
    verification.reject_reason = reject_reason
    verification.reviewed_at = datetime.now(timezone.utc)
    await session.commit()
    await session.refresh(verification)
    return verification
    
async def submit_id_verification(
        session: AsyncSession,
        user: User,
        id_image: bytes,
        selfie: bytes,
        matcher: FaceMatcher,
        extractor: StudentNumberExtractor
) -> UserVerification:
    user_id = user.id

    if user.id_verified_at is not None:
        raise AlreadyVerifiedError()

    if await enforce_verification_attempt_limit(session, user_id) >= settings.max_verification_attempts_per_day:
        raise VerificationAttemptsExceededError()

    # Record the attempt as pending before comparison
    verification_id = uuid.uuid4()
    session.add(UserVerification(
        id = verification_id,
        user_id = user_id,
        provider = matcher.name,
        status = "pending"
    )) 
    await session.commit()

    # 1.5 get the student number
    try:
        student_number = await extractor.extract(id_image)

    except StudentNumberNotFoundError:
        return await _finish(session, verification_id, "rejected", None, "student_number_not_found")
    # 2. Compare the faces
    try:
        match_score = await matcher.compare(id_image, selfie)
    except NoFaceDetectedError:
        return await _finish(session, verification_id, "rejected", None, "no_face_detected")
    except MatcherUnavailableError:
        await _finish(session, verification_id, "rejected", None, "provider_error")
        raise MatcherUnavailableError()

    # 3. Decide
    if match_score < settings.face_match_threshold:
        return await _finish(session, verification_id, "rejected", match_score, "face_did_not_match")

    # 4. Approved: copy the student number onto the user
    try:
        await session.execute(
            update(User)
            .where(User.id == user.id)
            .values(
                student_number=student_number,
                id_verified_at=datetime.now(timezone.utc)
            )
            .execution_options(synchronize_session=False)
        )
    # Guard againts duplicates
    except IntegrityError:
        await session.rollback()
        return await _finish(session, verification_id, "rejected", match_score, "student_number_taken")

    return await _finish(session, verification_id, "approved", match_score, None)
    
async def get_verification_status(session: AsyncSession, user: User) -> dict:
    latest = await session.scalar(
        select(UserVerification)
        .where(UserVerification.user_id == user.id)
        .order_by(UserVerification.created_at.desc())
        .limit(1)
    )
    used = await enforce_verification_attempt_limit(session, user.id)
    return {
        "id_verified": user.id_verified_at is not None,
        "latest_status": latest.status if latest else None,
        "reject_reason": latest.reject_reason if latest else None,
        "attempts_left": max(0, settings.max_verification_attempts_per_day - used),
    }

