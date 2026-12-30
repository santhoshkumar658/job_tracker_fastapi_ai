from typing import Annotated
import uuid

from fastapi import APIRouter, Depends, status, HTTPException
from app.schemas.user import UserOut
from fastapi.security import OAuth2PasswordBearer

from app.core.security import decode_token
from app.db.session import get_db
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User

router = APIRouter(prefix="/users",tags=["users"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

@router.get("/me",response_model=UserOut)
async def get_my_profile(token: Annotated[str, Depends(oauth2_scheme)], db: Annotated[AsyncSession,Depends(get_db)]):
    print("myprofile endpoint")
    user_id = decode_token(token, "access")

    if user_id is None:
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail="could not validate credintials",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = await db.get(User, uuid.UUID(user_id))
    return user

    
    