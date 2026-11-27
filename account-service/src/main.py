import uvicorn
from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse

from sqlalchemy import text
from sqlalchemy.orm import Session

from src.core.db import get_db
from src.core.config import settings
from src.exceptions.handlers import register_exception_handlers

from src.account.router import router as users_router
from src.verification.router import router as verification_router

app = FastAPI()

register_exception_handlers(app)

app.include_router(users_router, prefix="/api/account", tags=["users"])
app.include_router(verification_router, prefix="/api/verification", tags=["verification"])
#check database connection
@app.get("/health/db")
async def health_db(db: Session = Depends(get_db)):
    row = db.execute(text("SELECT current_user, current_database()")).one()
    return {"user": row[0], "database": row[1]}

if __name__ == "__main__":
    uvicorn.run("src.main:app", host="127.0.0.1", port=settings.port, reload=True)