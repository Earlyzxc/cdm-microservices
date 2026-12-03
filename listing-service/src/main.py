import uvicorn
from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.db import get_db
from src.core.config import settings

app = FastAPI()

app.mount("/media", StaticFiles(directory="storage/public"), name="media")

@app.get("/health/db")
async def health_db(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute(text("SELECT 1"))
    except Exception as exc:
        return {"Database unavailable"}
    return {"status": "ok"}

@app.get("/")
async def root():
    return {"message:" "Hello World"}

if settings.use_local_storage:
    app.mount("/files", StaticFiles(directory=settings.local_storage_root), name="files")
    
if __name__ == "__main__":
    uvicorn.run("src.main:app", host="127.0.0.1", port=settings.port, reload=True)