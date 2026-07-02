"""Shared FastAPI dependencies (auth guard, etc.)."""

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_subject_from_token
from app.db.session import get_db
from app.models.user import User
from app.services.auth_service import get_user_by_id
from app.utils.exceptions import http_401

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Decode the Bearer token and return the authenticated User.

    Raises HTTP 401 if the token is invalid, expired, or the user is inactive.
    """
    try:
        user_id = get_subject_from_token(token)
    except JWTError:
        raise http_401("Invalid or expired token")

    user = await get_user_by_id(db, user_id)
    if not user:
        raise http_401("User not found")
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled",
        )
    return user
