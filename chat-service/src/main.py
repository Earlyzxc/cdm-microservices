import uvicorn, inspect
from fastapi import FastAPI

from contextlib import asynccontextmanager

from src.core.config import settings
from src.core.firestore import get_firestore
from src.chat.router import router as chat_router
from src.exceptions.handlers import register_exception_handlers

@asynccontextmanager
async def lifespan(app: FastAPI):
    db = get_firestore()                       # startup: fail fast on bad credentials
    yield
    close = getattr(db, "close", None)   
    if close is not None:
        result = close()
        if inspect.isawaitable(result):
            await result

app = FastAPI(title="Chat service", lifespan=lifespan)

register_exception_handlers(app)

app.include_router(chat_router, prefix="/api/chat", tags=["chat"])
    
if __name__ == "__main__":
    uvicorn.run("src.main:app", host="0.0.0.0", port=settings.port, reload=True)