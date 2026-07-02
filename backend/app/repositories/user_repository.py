"""
User repository — database access for the User model.
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Data access layer for User records."""

    def __init__(self, db: Session) -> None:
        super().__init__(User, db)

    def get_by_email(self, email: str) -> User | None:
        """Look up a user by their email address (case-sensitive)."""
        return (
            self.db.query(User)
            .filter(User.email == email)
            .first()
        )
