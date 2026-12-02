from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from typing import cast

from src.exceptions.base import (
    ApplicationException, ConflictError, ForbiddenError,
    NotFoundError, TooManyRequestsError, UnauthorizedError, BadRequestError,
    ServiceUnavailableError
)

STATUS_BY_CATEGORY = {
    NotFoundError: 404,
    ConflictError: 409,
    UnauthorizedError: 401,
    ForbiddenError: 403,
    TooManyRequestsError: 429,
    BadRequestError: 400,
    ServiceUnavailableError: 503,
    
}

def _make_handler(status_code: int):
    async def handler(request: Request, exc: Exception) -> JSONResponse:
        if not isinstance(exc, ApplicationException):
            raise exc
        headers = {"WWW-Authenticate": "Bearer"} if status_code == 401 else None
        return JSONResponse(
            status_code=status_code,
            content={"detail": exc.message, "code": exc.code}
        )
     
    return handler

def register_exception_handlers(app: FastAPI) -> None:
    for category, status_code in STATUS_BY_CATEGORY.items():
        app.add_exception_handler(category, _make_handler(status_code))

    #uncategorized:
    app.add_exception_handler(ApplicationException, _make_handler(500))
