from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.deps import get_db
from app.core.security import get_current_user, verify_password, password_hash
from app.models.user import User
from app.schemas.schemas import PasswordRequest

router = APIRouter()


@router.get("/api/users/me", status_code=status.HTTP_200_OK)
async def get_me(
    user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    query = select(User).where(User.id == user.id)
    res = await db.execute(query)
    return res.scalar_one_or_none()


@router.put("/api/users/me/change-password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    password_request: PasswordRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    query = select(User).where(User.id == user.id)
    res = await db.execute(query)
    user_model = res.scalar_one_or_none()
    if user_model is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not verify_password(password_request.old_password, user_model.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user_model.hashed_password = password_hash.hash(password_request.new_password)
    db.add(user_model)
    await db.commit()
