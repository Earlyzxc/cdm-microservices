import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func, exists

from src.account.exceptions import UserAlreadyExistsError, InvalidCredentialsError, InvalidRefreshTokenError
from src.account.models import User, RefreshToken
from src.account.schemas import UserRegister, UserLogin
from src.core.security import hash_password, verify_password, hash_token, generate_refresh_token
from src.core.config import settings

async def register_user(session: AsyncSession, data: UserRegister) -> User:
    user = User(
        username = data.username,
        password_hash = await hash_password(data.password),
        phone_number = data.phone_number
    )

    session.add(user)

    try:
        await session.commit()

    except IntegrityError as exc:
        await session.rollback()
        raise UserAlreadyExistsError from exc

    await session.refresh(user)

    return user

async def login_user(session: AsyncSession, data: UserLogin) -> User:
    
    user = await session.scalar(
        select(User).where(User.username == data.username)
    )

    if user is None or not await verify_password(data.password, user.password_hash): 
        raise InvalidCredentialsError()
    
    return user

async def username_taken(session: AsyncSession, username: str) -> bool:
    return bool(await session.scalar(select(exists().where(User.username == username))))

def _new_refresh_row(user_id: uuid.UUID) -> tuple[str, RefreshToken]:
    token = generate_refresh_token()
    row = RefreshToken(
        user_id = user_id,
        token_hash = hash_token(token),
        expires_at = datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days)
    )
    return token, row

async def issue_refresh_token(session: AsyncSession, user_id: uuid.UUID) -> str:
    token, row = _new_refresh_row(user_id)
    session.add(row)
    await session.commit()
    return token

async def rotate_refresh_token(session: AsyncSession, token: str) -> tuple[User, str]:
    user_id = await session.scalar(
        update(RefreshToken)
        .where(
            RefreshToken.token_hash == hash_token(token),
            RefreshToken.revoked_at.is_(None),
            RefreshToken.expires_at > func.now())
        .values(revoked_at=func.now())
        .returning(RefreshToken.user_id)
        .execution_options(synchronize_session=False)
        )
    if user_id is None:
        await session.rollback()
        raise InvalidRefreshTokenError()

    user = await session.get(User, user_id)
    if user is None:
        await session.rollback()
        raise InvalidRefreshTokenError()
    
    new_token, row = _new_refresh_row(user_id)
    session.add(row)
    await session.commit()
    return user, new_token

async def revoke_refresh_token(session: AsyncSession, token: str) -> None:
    await session.execute(
        update(RefreshToken)
        .where(
            RefreshToken.token_hash == hash_token(token),
            RefreshToken.revoked_at.is_(None)
        )
        .values(revoked_at=func.now())
        .execution_options(synchronize_session=False)
    )
    await session.commit()

async def revoke_all_refresh_tokens(session: AsyncSession, user_id: uuid.UUID) -> None:
    await session.execute(
        update(RefreshToken)
        .where(
            RefreshToken.user_id == user_id,
            RefreshToken.revoked_at.is_(None)
        )
        .values(revoked_at=func.now())
        .execution_options(synchronize_session=False)
    )
    await session.commit()