"""
Pydantic v2 schemas for authentication requests and responses.
"""

from __future__ import annotations

from pydantic import BaseModel, EmailStr, Field

from app.core.enums import UserRole


class LoginRequest(BaseModel):
    """Credentials submitted to the /auth/login endpoint."""

    email: EmailStr
    password: str = Field(..., min_length=1)


class UserInfo(BaseModel):
    """Minimal user representation embedded in the token response."""

    id: str
    email: str
    role: UserRole


class TokenResponse(BaseModel):
    """Successful authentication response."""

    access_token: str
    token_type: str = "bearer"
    user: UserInfo
