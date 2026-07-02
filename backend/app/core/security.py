"""
Security utilities: password hashing and JWT token management.

Design:
- Passwords are hashed with bcrypt via passlib (industry standard).
- JWTs contain minimal claims: `sub` (user ID) and `exp` (expiry).
- The `sub` claim stores the user's UUID string — resolved to a User
  object by the auth dependency on each request.
- Token decoding raises `AuthenticationError` (domain exception) so
  route handlers and dependencies don't need to know about JWT internals.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.core.config import settings
from app.core.exceptions import AuthenticationError

# ---------------------------------------------------------------------------
# Password hashing (using bcrypt directly — compatible with Python 3.13)
# ---------------------------------------------------------------------------


def hash_password(plain_password: str) -> str:
    """Return a bcrypt hash of the given plaintext password."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Return True if the plaintext password matches the stored hash."""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8"),
    )


# ---------------------------------------------------------------------------
# JWT token management
# ---------------------------------------------------------------------------

def create_access_token(user_id: str) -> str:
    """
    Create a signed JWT access token for the given user ID.

    The token encodes:
        sub: user UUID string
        exp: expiry timestamp (UTC)
        iat: issued-at timestamp (UTC)
    """
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)

    payload: dict[str, str | datetime] = {
        "sub": user_id,
        "iat": now,
        "exp": expire,
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM,
    )


def decode_access_token(token: str) -> str:
    """
    Decode and validate a JWT access token.

    Returns:
        The user ID (``sub`` claim) if the token is valid.

    Raises:
        AuthenticationError: if the token is expired, malformed, or has an
            invalid signature.
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM],
        )
        user_id: str | None = payload.get("sub")
        if user_id is None:
            raise AuthenticationError("Token is missing subject claim.")
        return user_id
    except jwt.ExpiredSignatureError as exc:
        raise AuthenticationError("Token has expired.") from exc
    except jwt.InvalidTokenError as exc:
        raise AuthenticationError("Token is invalid.") from exc
