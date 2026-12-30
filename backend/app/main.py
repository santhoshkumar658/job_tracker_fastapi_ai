from fastapi import FastAPI , Depends
from app.core.config import settings
from datetime import datetime
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from sqlalchemy import text
from app.api import auth , users

app = FastAPI(title=settings.app_name)
app.include_router(auth.router)

app.include_router(users.router)

@app.get("/")
async def home():

    return {"message": "welcome to the job tracker API"}

@app.get("/health")
async def health(db: Annotated[AsyncSession, Depends(get_db)]):
    await db.execute(text("SELECT 1"))
    return {"status": "ok","database":"okery"}

@app.get("/about")
async def about():
    return{"message": "This is a job tracker API built with FastAPI."}