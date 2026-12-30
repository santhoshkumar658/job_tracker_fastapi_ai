
from fastapi.concurrency import run_in_threadpool

from sqlalchemy import select
from typing_extensions import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends , APIRouter, HTTPException , status
from app.models.user import User

from app.schemas.user import UserCreate,UserOut
from app.db.session import get_db
from app.core.security import create_refresh_token, decode_token, hash_password ,verify_password , create_access_token
from app.schemas.token import Token
from fastapi.security import OAuth2PasswordRequestForm

from app.schemas.token import RefreshRequest,AccessToken

router = APIRouter(prefix="/auth",tags=["auth"])

@router.post("/signup",response_model=UserOut,status_code=status.HTTP_201_CREATED)
async def signup(user_in: UserCreate,db: Annotated[AsyncSession, Depends(get_db)]):
    
    email = user_in.email.lower()
    # look for existing user with the same email
    result=await db.execute(select(User).where(User.email== email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Email already registered")
    hashed = await run_in_threadpool(hash_password,user_in.password)

    user = User(email=email,hashed_password=hashed,full_name=user_in.full_name)

    db.add(user) #stagging it keeps everythin ready
    await db.commit() #save to the database
    await db.refresh(user) #refresh the user object to get the id and created_at
    return user


@router.post("/login", response_model=Token)
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[AsyncSession, Depends(get_db)],
):  
    email = form_data.username.lower()
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    login_error= HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if user is None:
        raise login_error

    #wrong password
    if not await run_in_threadpool(verify_password, form_data.password, user.hashed_password):
        raise login_error

    #email and password are correct
    return Token(
         access_token=create_access_token(str(user.id)),
         refresh_token=create_refresh_token(str(user.id))
    )


@router.post("/refresh", response_model=AccessToken)
async def refresh(body: RefreshRequest):
    user_id= decode_token(body.refresh_token,"refresh")

    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"}

        )
    return AccessToken(access_token=create_access_token(user_id))