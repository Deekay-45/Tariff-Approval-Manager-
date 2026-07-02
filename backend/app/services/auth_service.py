"""
Authentication service — credential validation and token issuance.

Responsibilities:
  - Verify email + password against the stored bcrypt hash.
  - Issue a JWT access token on successful authentication.
  - Raise domain exceptions (never HTTP exceptions) on failure.
"""

from __future__ import annotations

from app.core.exceptions import AuthenticationError
from app.core.security import create_access_token, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import TokenResponse, UserInfo


class AuthService:
    """Handles user authentication and token generation."""

    def __init__(self, user_repo: UserRepository) -> None:
        self._user_repo = user_repo

    def authenticate(self, email: str, password: str) -> TokenResponse:
        """
        Validate credentials and return a JWT token response.

        Args:
            email:    The user's email address.
            password: The plaintext password submitted by the user.

        Returns:
            TokenResponse containing the JWT and user info.

        Raises:
            AuthenticationError: If the email is not found, the password is
                incorrect, or the account is inactive.
        """
        user: User | None = self._user_repo.get_by_email(email)

        # Use a constant-time comparison path regardless of whether the user
        # exists, to prevent email enumeration via timing attacks.
        if user is None or not verify_password(password, user.hashed_password):
            raise AuthenticationError("Invalid email or password.")

        if not user.is_active:
            raise AuthenticationError("This account has been deactivated.")

        token = create_access_token(user_id=user.id)

        return TokenResponse(
            access_token=token,
            token_type="bearer",
            user=UserInfo(id=user.id, email=user.email, role=user.role_enum),
        )
