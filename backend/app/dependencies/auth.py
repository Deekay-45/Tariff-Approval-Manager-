"""
Authentication dependency — resolves the current user from a JWT token.

This module provides the `get_current_user` FastAPI dependency which:
  1. Extracts the Bearer token from the Authorization header.
  2. Decodes and validates the JWT.
  3. Resolves the user ID to a User ORM object.
  4. Raises AuthenticationError (→ 401) if any step fails.

All protected endpoints declare this as a dependency:
    current_user: User = Depends(get_current_user)
"""

from __future__ import annotations

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.exceptions import AuthenticationError
from app.core.security import decode_access_token
from app.database.session import get_db
from app.models.user import User
from app.repositories.user_repository import UserRepository

# HTTPBearer extracts the token from "Authorization: Bearer <token>" header.
# auto_error=False lets us raise our own domain exception instead of FastAPI's default.
_bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    FastAPI dependency that resolves the authenticated user from a JWT.

    Usage:
        @router.get("/protected")
        def protected_endpoint(current_user: User = Depends(get_current_user)):
            ...

    Raises:
        AuthenticationError: If the token is missing, invalid, or the user
                             no longer exists in the database.
    """
    if credentials is None:
        raise AuthenticationError("Authorization header is missing or malformed.")

    # Decode and validate the token — raises AuthenticationError on failure
    user_id = decode_access_token(credentials.credentials)

    # Resolve the user from the database
    user_repo = UserRepository(db)
    user = user_repo.get_by_id(user_id)

    if user is None:
        raise AuthenticationError("The user associated with this token no longer exists.")

    if not user.is_active:
        raise AuthenticationError("This account has been deactivated.")

    return user
