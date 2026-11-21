from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.account.exceptions import UserAlreadyExistsError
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
        raise UserAlreadyExistsError from exc

    await session.refresh(user)
    return user