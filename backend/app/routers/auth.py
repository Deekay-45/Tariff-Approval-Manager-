"""
Authentication router.

Endpoints:
    POST /auth/login  — Exchange credentials for a JWT token.

Route handlers in this module perform no business logic. They delegate
entirely to AuthService and return the result.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, TokenResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=200,
    summary="Authenticate and receive a JWT access token.",
)
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """
    Authenticate with email and password.

    Returns a JWT Bearer token valid for the configured session duration.
    Use the token in the `Authorization: Bearer <token>` header for all
    subsequent protected requests.
    """
    service = AuthService(UserRepository(db))
    return service.authenticate(payload.email, payload.password)
