"""
Generic base repository using SQLAlchemy 2.0.

Design principles:
  - Services depend on repository interfaces (concrete classes here, but
    swappable via constructor injection for testing).
  - Repositories NEVER contain business logic — only database operations.
  - All methods are typed; `T` is bound to SQLAlchemy ORM model types.
  - Sessions are injected — repositories do not own session lifecycle.
"""

from __future__ import annotations

from typing import Generic, TypeVar

from sqlalchemy.orm import Session

from app.database.base import Base

T = TypeVar("T", bound=Base)


class BaseRepository(Generic[T]):
    """
    Generic CRUD repository.

    Subclasses must call `super().__init__(model, db)` and can override
    or extend any method for domain-specific query logic.
    """

    def __init__(self, model: type[T], db: Session) -> None:
        self._model = model
        self._db = db

    @property
    def db(self) -> Session:
        """Expose the session for subclass queries."""
        return self._db

    def get_by_id(self, record_id: str) -> T | None:
        """Return a single record by primary key, or None if not found."""
        return self._db.get(self._model, record_id)

    def get_all(self) -> list[T]:
        """Return all records of this model type. Use with caution on large tables."""
        return self._db.query(self._model).all()

    def add(self, instance: T) -> T:
        """
        Persist a new instance.

        Flushes to the database so the generated PK is available,
        but does not commit — the caller controls transaction boundaries.
        """
        self._db.add(instance)
        self._db.flush()
        self._db.refresh(instance)
        return instance

    def delete(self, instance: T) -> None:
        """Hard-delete a record. Caller must ensure constraints allow deletion."""
        self._db.delete(instance)
        self._db.flush()

    def flush(self) -> None:
        """Flush pending changes to the DB connection (within the current transaction)."""
        self._db.flush()

    def refresh(self, instance: T) -> T:
        """
        Flush pending changes and then reload the instance from the database.

        Flush is required before refresh so that any in-memory mutations
        (e.g., status changes) are written to the connection-level cache
        before the SELECT that refresh() executes reads them back.
        """
        self._db.flush()
        self._db.refresh(instance)
        return instance
