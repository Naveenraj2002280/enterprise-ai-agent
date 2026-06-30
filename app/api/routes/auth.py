"""Authentication routes: register, login, me."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.auth import TokenResponse, UserRegisterRequest, UserLoginRequest, UserResponse
from app.schemas.response import SuccessResponse
from app.services.auth_service import authenticate_user, issue_token, register_user
from app.utils.exceptions import AppException
from app.api.routes._deps import get_current_user
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=SuccessResponse[UserResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
async def register(
    payload: UserRegisterRequest,
    db: AsyncSession = Depends(get_db),
) -> SuccessResponse[UserResponse]:
    user = await register_user(
        db,
        username=payload.username,
        email=payload.email,
        password=payload.password,
        full_name=payload.full_name,
    )
    return SuccessResponse(
        data=UserResponse.model_validate(user),
        message="Registration successful",
    )


@router.post(
    "/login",
    response_model=SuccessResponse[TokenResponse],
    summary="Obtain an access token",
)
async def login(
    payload: UserLoginRequest,
    db: AsyncSession = Depends(get_db),
) -> SuccessResponse[TokenResponse]:
    user = await authenticate_user(db, payload.username, payload.password)
    token_data = issue_token(user)
    return SuccessResponse(data=TokenResponse(**token_data), message="Login successful")


@router.get(
    "/me",
    response_model=SuccessResponse[UserResponse],
    summary="Get current user profile",
)
async def me(
    current_user: User = Depends(get_current_user),
) -> SuccessResponse[UserResponse]:
    return SuccessResponse(data=UserResponse.model_validate(current_user))
