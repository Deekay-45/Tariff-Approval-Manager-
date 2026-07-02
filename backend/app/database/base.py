"""
SQLAlchemy declarative base and shared column mixins.

All ORM models inherit from `Base`. The `TimestampMixin` and `UUIDMixin`
are applied to every table to ensure consistent audit fields and UUID
primary keys across the schema.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """
    Project-wide SQLAlchemy declarative base.

    Using the modern SQLAlchemy 2.0 `DeclarativeBase` style for full
    type-safety with `Mapped[]` annotations and strict typing support.
    """

    pass


class UUIDMixin:
    """
    Provides a UUID v4 primary key column.

    UUID strings are stored as VARCHAR(36) for SQLite compatibility.
    When migrating to PostgreSQL, the column type can be switched to
    the native UUID type via Alembic without changing application code.
    """

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
        index=True,
    )


class TimestampMixin:
    """
    Provides automatic `created_at` and `updated_at` UTC timestamp columns.

    - `created_at` is set once on INSERT and never changes.
    - `updated_at` is updated automatically on every UPDATE via `onupdate`.
    - All timestamps are stored in UTC (timezone-naive in SQLite, but
      all application code treats them as UTC consistently).
    """

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        server_default=func.now(),
    )
