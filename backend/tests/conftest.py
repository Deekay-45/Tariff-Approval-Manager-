"""
Pytest fixtures and configuration for backend testing.

Sets up:
  - An in-memory SQLite database (`sqlite://`) for test isolation.
  - Automatic schema generation on start.
  - Seeded users (Creator, Approver, Viewer) with pre-cached passwords.
  - Authorized HTTP clients with pre-injected JWT headers.
  - Transaction rollback per test for clean state.
"""

from __future__ import annotations

from collections.abc import Generator
from datetime import date, datetime, timezone
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.core.enums import UserRole
from app.core.security import create_access_token, hash_password
from app.database.base import Base
from app.database.session import get_db
from app.main import create_application
from app.models.user import User

# Use an in-memory SQLite database with StaticPool to keep the connection
# open across the session life.
TEST_DATABASE_URL = "sqlite://"


@pytest.fixture(scope="session")
def engine():
    """Create a single engine for the duration of the test session."""
    test_engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=test_engine)
    yield test_engine
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def db_session(engine) -> Generator[Session, None, None]:
    """
    Provide an isolated database session per test.
    Wraps execution in a transaction and rolls it back on completion.
    """
    connection = engine.connect()
    transaction = connection.begin()
    session_factory = sessionmaker(bind=connection, expire_on_commit=False)
    session = session_factory()

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def seed_users(db_session: Session) -> dict[UserRole, User]:
    """Seed the database with Creator, Approver, and Viewer accounts."""
    users: dict[UserRole, User] = {}
    hashed = hash_password(settings.SEED_USER_PASSWORD)

    roles = [
        ("creator@test.com", UserRole.CREATOR),
        ("approver@test.com", UserRole.APPROVER),
        ("viewer@test.com", UserRole.VIEWER),
    ]

    for email, role in roles:
        user = User(
            id=f"usr-{role.value.lower()}-id",
            email=email,
            hashed_password=hashed,
            role=role.value,
            is_active=True,
        )
        db_session.add(user)
        users[role] = user

    db_session.flush()
    return users


@pytest.fixture(scope="function")
def app(db_session: Session) -> Generator[create_application, None, None]:
    """
    Create a FastAPI application instance overriding the get_db dependency
    to yield our isolated test session.
    """
    fastapi_app = create_application()

    def _override_get_db() -> Generator[Session, None, None]:
        try:
            yield db_session
        finally:
            pass

    fastapi_app.dependency_overrides[get_db] = _override_get_db
    yield fastapi_app
    fastapi_app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def client(app) -> TestClient:
    """Anonymous API test client."""
    return TestClient(app)


@pytest.fixture(scope="function")
def creator_token(seed_users) -> str:
    """Valid JWT token string for the CREATOR user."""
    return create_access_token(seed_users[UserRole.CREATOR].id)


@pytest.fixture(scope="function")
def approver_token(seed_users) -> str:
    """Valid JWT token string for the APPROVER user."""
    return create_access_token(seed_users[UserRole.APPROVER].id)


@pytest.fixture(scope="function")
def viewer_token(seed_users) -> str:
    """Valid JWT token string for the VIEWER user."""
    return create_access_token(seed_users[UserRole.VIEWER].id)


@pytest.fixture(scope="function")
def client_creator(app, creator_token) -> TestClient:
    """Authorized TestClient injecting Creator credentials into headers."""
    test_client = TestClient(app)
    test_client.headers.update({"Authorization": f"Bearer {creator_token}"})
    return test_client


@pytest.fixture(scope="function")
def client_approver(app, approver_token) -> TestClient:
    """Authorized TestClient injecting Approver credentials into headers."""
    test_client = TestClient(app)
    test_client.headers.update({"Authorization": f"Bearer {approver_token}"})
    return test_client


@pytest.fixture(scope="function")
def client_viewer(app, viewer_token) -> TestClient:
    """Authorized TestClient injecting Viewer credentials into headers."""
    test_client = TestClient(app)
    test_client.headers.update({"Authorization": f"Bearer {viewer_token}"})
    return test_client
