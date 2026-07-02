"""
User ORM model.

Represents authenticated users of the system. Users are seeded at startup;
no self-registration functionality exists. Each user has exactly one role
which governs all permission checks throughout the application.
"""

from __future__ import annotations

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import UserRole
from app.database.base import Base, TimestampMixin, UUIDMixin


class User(UUIDMixin, TimestampMixin, Base):
    """
    Represents an authenticated system user.

    Relationships:
        - created_tariffs: all Tariff records created by this user
        - approved_tariffs: all Tariff records approved/rejected by this user
    """

    __tablename__ = "users"

    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
        index=True,
    )
    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        # Stored as string for SQLite compatibility; validated at app layer
    )
    is_active: Mapped[bool] = mapped_column(
        default=True,
        nullable=False,
    )

    # ---------------------------------------------------------------------------
    # Relationships (lazy='select' is the default; explicit for clarity)
    # ---------------------------------------------------------------------------

    created_tariffs: Mapped[list["Tariff"]] = relationship(  # noqa: F821
        "Tariff",
        foreign_keys="Tariff.created_by",
        back_populates="creator",
        lazy="select",
    )
    approved_tariffs: Mapped[list["Tariff"]] = relationship(  # noqa: F821
        "Tariff",
        foreign_keys="Tariff.approved_by",
        back_populates="approver",
        lazy="select",
    )

    # ---------------------------------------------------------------------------
    # Helpers
    # ---------------------------------------------------------------------------

    @property
    def role_enum(self) -> UserRole:
        """Return the role as a typed enum value."""
        return UserRole(self.role)

    def __repr__(self) -> str:
        return f"<User id={self.id!r} email={self.email!r} role={self.role!r}>"
