"""Pydantic schemas for authentication endpoints."""

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.utils.validators import is_password_strong, is_valid_username


class UserRegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, examples=["john_doe"])
    email: EmailStr
    password: str = Field(..., min_length=8, examples=["Str0ngPass!"])
    full_name: str | None = Field(default=None, max_length=255)

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        if not is_valid_username(v):
            raise ValueError("Username must be 3–50 alphanumeric characters, dashes, or underscores")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not is_password_strong(v):
            raise ValueError("Password must be at least 8 characters with a letter and a digit")
        return v


class UserLoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds


class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    full_name: str | None
    is_active: bool

    model_config = {"from_attributes": True}
