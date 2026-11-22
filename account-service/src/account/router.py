from fastapi import APIRouter, Depends, status

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.db import get_db
from src.core.security import create_access_token
from src.account.schemas import UserRegister, UserLogin, UserResponse, Token
from src.account import service


router = APIRouter()

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(data: UserRegister, session: AsyncSession = Depends(get_db)):
    return await service.register_user(session, data)

@router.post("/login", response_model=Token)
async def login(data: UserLogin, session: AsyncSession = Depends(get_db)):
     user = await service.login_user(session, data)
     return Token(access_token=create_access_token(user.id))