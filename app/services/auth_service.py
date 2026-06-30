"""Authentication and user management service."""

import uuid
from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.logging import get_logger
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.utils.exceptions import ConflictException, UnauthorizedException

logger = get_logger(__name__)


async def register_user(
    db: AsyncSession,
    username: str,
    email: str,
    password: str,
    full_name: str | None = None,
) -> User:
    """Create a new user account.

    Raises:
        ConflictException: If username or email is already taken.
    """
    # Check for duplicate username
    existing = await db.execute(select(User).where(User.username == username))
    if existing.scalar_one_or_none():
        raise ConflictException("Username")

    # Check for duplicate email
    existing_email = await db.execute(select(User).where(User.email == email))
    if existing_email.scalar_one_or_none():
        raise ConflictException("Email")

    user = User(
        id=uuid.uuid4(),
        username=username,
        email=email,
        hashed_password=hash_password(password),
        full_name=full_name,
    )
    db.add(user)
    await db.flush()
    logger.info("User registered", username=username)
    return user


async def authenticate_user(
    db: AsyncSession,
    username: str,
    password: str,
) -> User:
    """Verify credentials and return the matching User.

    Raises:
        UnauthorizedException: If credentials are invalid or account is inactive.
    """
    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()

    if not user or not verify_password(password, user.hashed_password):
        raise UnauthorizedException("Incorrect username or password")

    if not user.is_active:
        raise UnauthorizedException("Account is disabled")

    return user


def issue_token(user: User) -> dict:
    """Generate a JWT access token for the user.

    Returns:
        Dict with access_token, token_type, expires_in.
    """
    expires = timedelta(minutes=settings.access_token_expire_minutes)
    token = create_access_token(subject=str(user.id), expires_delta=expires)
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": int(expires.total_seconds()),
    }


async def get_user_by_id(db: AsyncSession, user_id: str) -> User | None:
    result = await db.execute(select(User).where(User.id == uuid.UUID(user_id)))
    return result.scalar_one_or_none()
