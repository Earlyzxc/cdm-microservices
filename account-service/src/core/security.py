# core/security.py
import asyncio
from pwdlib import PasswordHash

_hasher = PasswordHash.recommended()

async def hash_password(password: str) -> str:
    return await asyncio.to_thread(_hasher.hash, password)

async def verify_password(password: str, hashed: str) -> bool:
    return await asyncio.to_thread(_hasher.verify, password, hashed)