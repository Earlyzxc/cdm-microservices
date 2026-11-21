from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.exceptions.api_exception import APIException
from src.account.models import User
from src.account.schemas import UserRegister
from src.core.security import hash_password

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
        raise APIException(
            status_code=409,
            message="Username or phone number already in use"
        ) from exc

    await session.refresh(user)
    return user