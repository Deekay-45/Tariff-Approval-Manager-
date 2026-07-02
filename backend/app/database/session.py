"""
Database engine and session factory configuration.

Architecture notes:
- The engine is created once from `DATABASE_URL` in settings.
- `SessionLocal` is a session factory; sessions are created per request.
- `get_db()` is a FastAPI dependency that yields a session and guarantees
  commit on success, rollback on any exception, and closure in all cases.
- `connect_args={"check_same_thread": False}` is required only for SQLite
  in multi-threaded environments (FastAPI uses a thread pool).
- When switching to PostgreSQL, remove `connect_args` and update `DATABASE_URL`.
"""

from __future__ import annotations

from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

_connect_args: dict[str, bool] = {}

if settings.DATABASE_URL.startswith("sqlite"):
    # Required for SQLite to work correctly with FastAPI's thread pool
    _connect_args = {"check_same_thread": False}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=_connect_args,
    # Echo SQL statements in development; controlled via settings
    echo=settings.SQL_ECHO,
    # Pool configuration — SQLite does not benefit from pooling,
    # but this is kept for PostgreSQL compatibility
    pool_pre_ping=True,
)


# ---------------------------------------------------------------------------
# Enable WAL mode for SQLite (dramatically improves concurrent read performance)
# ---------------------------------------------------------------------------

@event.listens_for(engine, "connect")
def _set_sqlite_pragmas(dbapi_connection, connection_record) -> None:  # type: ignore[no-untyped-def]
    """
    Configure SQLite pragmas on each new connection.

    - WAL mode: enables concurrent reads during writes
    - foreign_keys: enforces referential integrity (off by default in SQLite)
    """
    if settings.DATABASE_URL.startswith("sqlite"):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


# ---------------------------------------------------------------------------
# Session factory
# ---------------------------------------------------------------------------

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,  # Avoid lazy-load issues after commit
)


# ---------------------------------------------------------------------------
# FastAPI dependency
# ---------------------------------------------------------------------------

def get_db() -> Generator[Session, None, None]:
    """
    Yield a database session for the duration of a single request.

    Usage:
        @router.get("/items")
        def list_items(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
