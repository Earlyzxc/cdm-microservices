import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from src.account.exceptions import InvalidTokenError, TokenExpiredError
from src.core.db import get_db
from src.core.security import decode_access_token
from src.account.models import User  

bearer = HTTPBearer(auto_error=False)

async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    session: AsyncSession = Depends(get_db),
) -> User:
    if credentials is None:
        raise InvalidTokenError()

    try:
        user_id = decode_access_token(credentials.credentials)
    except jwt.ExpiredSignatureError as exc:
        raise TokenExpiredError() from exc
    except (jwt.PyJWTError, KeyError, ValueError) as exc:
        raise InvalidTokenError() from exc

    user = await session.get(User, user_id)
    if user is None:
        raise InvalidTokenError()
    return user