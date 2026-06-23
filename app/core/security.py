import jwt
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash
from typing import Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timedelta, datetime, timezone
from app.db.deps import get_db
from app.core.config import settings
from app.models.user import User
from app.schemas.schemas import TokenData

password_hash = PasswordHash.recommended()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/token")


def verify_password(plain_password, hashed_password):
    """
    Verify if the password is correct
    """
    return password_hash.verify(plain_password, hashed_password)


def get_password_hash(password):
    """
    Hash gievn password
    """
    return password_hash.hash(password)


async def get_user(db: AsyncSession, username: str):
    """
    Get user
    """
    query = select(User).where(User.username == username)
    res = await db.execute(query)
    return res.scalar_one_or_none()


async def authenticate_user(db, username: str, password: str):
    """
    Authenticate user with valid credentials
    """
    user = await get_user(db, username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user


def create_acces_token(data: dict, expires_delta: timedelta | None = None):
    """
    Create access token for a user with valid credentials
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM
    )
    return encoded_jwt


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)], db: AsyncSession = Depends(get_db)
):
    """
    Get current authenticated user with valid credentials
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except InvalidTokenError:
        raise credentials_exception
    user = await get_user(db, username=token_data.username)
    if user is None:
        raise credentials_exception
    return user
