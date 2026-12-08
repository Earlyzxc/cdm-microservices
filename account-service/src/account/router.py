from fastapi import APIRouter, Depends, status, Query

from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.db import get_db
from src.core.security import create_access_token
from src.account.models import User
from src.account.schemas import UserRegister, UserLogin, UserOut, Token, RefreshRequest, Username, UsernameAvailability
from src.account.service import username_taken, register_user, login_user, issue_refresh_token, rotate_refresh_token, revoke_refresh_token, revoke_all_refresh_tokens
from src.account.dependencies import get_current_user
from src.account.exceptions import InvalidRefreshTokenError

router = APIRouter()

@router.post("/register", response_model= UserOut, status_code=status.HTTP_201_CREATED)
async def register(data: UserRegister, session: AsyncSession = Depends(get_db)):
    return await register_user(session, data)

@router.post("/login", response_model=Token)
async def login(data: UserLogin, session: AsyncSession = Depends(get_db)):
     user = await login_user(session, data)
     return Token(access_token=create_access_token(user), refresh_token=await issue_refresh_token(session, user.id))

@router.get("/username-available", response_model=UsernameAvailability)
async def username_available(
    username: Annotated[Username, Query()],
    session: AsyncSession = Depends(get_db), 
):
    return UsernameAvailability(available=not await username_taken(session, username))

@router.get("/me", response_model= UserOut)
async def me(user: User = Depends(get_current_user)):
     return user

@router.post("/refresh", response_model=Token)
async def refresh(data: RefreshRequest, session: AsyncSession = Depends(get_db)):
     user, new_refresh_token = await rotate_refresh_token(session, data.refresh_token)
     
     return Token(
        access_token=create_access_token(user),
        refresh_token=new_refresh_token
     )

@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(data: RefreshRequest, session: AsyncSession = Depends(get_db)):
     await revoke_refresh_token(session, data.refresh_token)

@router.post("/logout_all", status_code=status.HTTP_204_NO_CONTENT)
async def logout_all(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
     await revoke_all_refresh_tokens(session, user.id)