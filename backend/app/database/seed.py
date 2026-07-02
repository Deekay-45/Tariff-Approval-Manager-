"""
Database seeder — populates initial required data.

This seeder is idempotent: running it multiple times will not create
duplicate records. It checks for existing records by email/name before
inserting.

Seeded data:
    Users:
        creator@example.com  → CREATOR
        approver@example.com → APPROVER
        viewer@example.com   → VIEWER

    Sample contracts and tariffs (for demonstration purposes) are also
    seeded so the application is immediately usable after first launch.
"""

from __future__ import annotations

import uuid
from datetime import date, datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.enums import ContainerSize, Currency, MoveType, TariffStatus, UserRole
from app.core.security import hash_password
from app.models.contract import Contract
from app.models.tariff import Tariff
from app.models.user import User


# ---------------------------------------------------------------------------
# User seed definitions
# ---------------------------------------------------------------------------

_SEED_USERS: list[dict[str, str]] = [
    {"email": "creator@example.com", "role": UserRole.CREATOR},
    {"email": "approver@example.com", "role": UserRole.APPROVER},
    {"email": "viewer@example.com", "role": UserRole.VIEWER},
]


def _seed_users(db: Session) -> dict[str, User]:
    """
    Ensure all seed users exist. Returns a mapping of email → User.
    Idempotent: skips users that already exist.
    """
    users: dict[str, User] = {}
    hashed = hash_password(settings.SEED_USER_PASSWORD)

    for user_def in _SEED_USERS:
        existing = db.query(User).filter(User.email == user_def["email"]).first()
        if existing:
            users[user_def["email"]] = existing
            continue

        user = User(
            id=str(uuid.uuid4()),
            email=user_def["email"],
            hashed_password=hashed,
            role=user_def["role"],
            is_active=True,
        )
        db.add(user)
        db.flush()  # Flush to get the generated ID for FK references
        users[user_def["email"]] = user
        print(f"[seed] Created user: {user.email} ({user.role})")

    return users


def _seed_sample_data(db: Session, users: dict[str, User]) -> None:
    """
    Seed one sample contract with representative tariffs across all statuses.
    Idempotent: skips if the sample contract already exists.
    """
    existing_contract = db.query(Contract).filter(
        Contract.name == "DEMO-CONTRACT-2025"
    ).first()

    if existing_contract:
        return  # Already seeded

    creator = users["creator@example.com"]
    approver = users["approver@example.com"]

    # -------------------------------------------------------------------
    # Contract
    # -------------------------------------------------------------------

    contract = Contract(
        id=str(uuid.uuid4()),
        name="DEMO-CONTRACT-2025",
        valid_from=date(2025, 1, 1),
        valid_until=date(2025, 12, 31),
    )
    db.add(contract)
    db.flush()

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    # -------------------------------------------------------------------
    # Approved tariff: 20FT IMPORT Jan–Jun
    # -------------------------------------------------------------------

    approved_tariff = Tariff(
        id=str(uuid.uuid4()),
        contract_id=contract.id,
        container_size=ContainerSize.TWENTY_FT,
        move_type=MoveType.IMPORT,
        currency=Currency.USD,
        price=1500.00,
        valid_from=date(2025, 1, 1),
        valid_until=date(2025, 6, 30),
        status=TariffStatus.APPROVED,
        created_by=creator.id,
        approved_by=approver.id,
        rejected_reason=None,
        created_at=now,
        updated_at=now,
    )
    db.add(approved_tariff)

    # -------------------------------------------------------------------
    # Pending tariff: 40FT EXPORT Jul–Dec
    # -------------------------------------------------------------------

    pending_tariff = Tariff(
        id=str(uuid.uuid4()),
        contract_id=contract.id,
        container_size=ContainerSize.FORTY_FT,
        move_type=MoveType.EXPORT,
        currency=Currency.EUR,
        price=2200.00,
        valid_from=date(2025, 7, 1),
        valid_until=date(2025, 12, 31),
        status=TariffStatus.PENDING,
        created_by=creator.id,
        approved_by=None,
        rejected_reason=None,
        created_at=now,
        updated_at=now,
    )
    db.add(pending_tariff)

    # -------------------------------------------------------------------
    # Draft tariff: 45FT TRANSSHIPMENT full year
    # -------------------------------------------------------------------

    draft_tariff = Tariff(
        id=str(uuid.uuid4()),
        contract_id=contract.id,
        container_size=ContainerSize.FORTY_FIVE_FT,
        move_type=MoveType.TRANSSHIPMENT,
        currency=Currency.USD,
        price=3100.00,
        valid_from=date(2025, 3, 1),
        valid_until=date(2025, 9, 30),
        status=TariffStatus.DRAFT,
        created_by=creator.id,
        approved_by=None,
        rejected_reason=None,
        created_at=now,
        updated_at=now,
    )
    db.add(draft_tariff)

    # -------------------------------------------------------------------
    # Rejected tariff: 20FT EXPORT with reason
    # -------------------------------------------------------------------

    rejected_tariff = Tariff(
        id=str(uuid.uuid4()),
        contract_id=contract.id,
        container_size=ContainerSize.TWENTY_FT,
        move_type=MoveType.EXPORT,
        currency=Currency.USD,
        price=950.00,
        valid_from=date(2025, 4, 1),
        valid_until=date(2025, 10, 31),
        status=TariffStatus.REJECTED,
        created_by=creator.id,
        approved_by=approver.id,
        rejected_reason="Price does not match the agreed rate sheet for Q2-Q3 2025.",
        created_at=now,
        updated_at=now,
    )
    db.add(rejected_tariff)

    print(f"[seed] Created sample contract: {contract.name} with 4 tariffs")


def run_seed(db: Session) -> None:
    """
    Entry point for the seeder. Call this from the application lifespan.

    Args:
        db: An active SQLAlchemy session. The caller is responsible for
            committing or rolling back after this function returns.
    """
    print("[seed] Starting database seed...")
    users = _seed_users(db)
    _seed_sample_data(db, users)
    print("[seed] Seed complete.")
