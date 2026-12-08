import asyncio, uuid, jwt, secrets, hashlib

from datetime import datetime, timedelta, timezone

from pwdlib import PasswordHash

from src.core.config import settings
from src.account.models import User

_hasher = PasswordHash.recommended()

async def hash_password(password: str) -> str:
    return await asyncio.to_thread(_hasher.hash, password)

async def verify_password(password: str, hashed: str) -> bool:
    return await asyncio.to_thread(_hasher.verify, password, hashed)

def create_access_token(user: User) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user.id),
        "iat": now,
        "username": user.username,
        "id_verified": user.id_verified_at is not None,
        "exp": now + timedelta(minutes=settings.access_token_expire_minutes),
    }
    return jwt.encode(payload, settings.secret_key, algorithm = settings.algorithm)

def decode_access_token(token: str) -> uuid.UUID:
    payload = jwt.decode(
        token, settings.secret_key, algorithms=[settings.algorithm]
    )
    return uuid.UUID(payload["sub"])

def generate_refresh_token() -> str:
    return secrets.token_urlsafe(32)

def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()