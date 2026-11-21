from fastapi import APIRouter, Depends, status

from src.core.db import get_db
from src.account.schemas import UserRegister, UserResponse
from src.account import service

router = APIRouter()

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(data: UserRegister, session=Depends(get_db)):
    return await service.register_user(session, data)