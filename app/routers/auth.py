from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.deps import get_db
from app.core.config import settings
from app.core.security import authenticate_user, create_acces_token, password_hash
from app.models.user import User
from app.schemas.schemas import Token, UserRequest

router = APIRouter()


@router.post("/api/token", status_code=status.HTTP_200_OK)
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: AsyncSession = Depends(get_db),
) -> Token:
    """
    Generate access token for the user with valid credentials
    """
    user = await authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_acces_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")


@router.post("/api/register", status_code=status.HTTP_201_CREATED)
async def register(user_request: UserRequest, db: AsyncSession = Depends(get_db)):
    """
    Register a new user
    """
    create_user_model = User(
        username=user_request.username,
        email=user_request.email,
        hashed_password=password_hash.hash(user_request.password),
    )
    db.add(create_user_model)
    await db.commit()
