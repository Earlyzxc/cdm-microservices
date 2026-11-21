from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.account.exceptions import UserAlreadyExistsError, InvalidCredentialsError 
from src.account.models import User
from src.account.schemas import UserRegister, UserLogin
from src.core.security import hash_password, verify_password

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