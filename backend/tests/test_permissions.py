"""
Tests verifying role-based permissions (RBAC) and constraints:
  - Creator cannot approve or reject.
  - Approver cannot create or edit tariffs.
  - Approver cannot approve their own tariff.
  - Viewer cannot see non-APPROVED tariffs.
  - Viewer cannot edit or delete anything.
"""

from __future__ import annotations

from datetime import date
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.contract import Contract
from app.models.tariff import Tariff


def _setup_tariff_draft(db: Session, creator_id: str = "usr-creator-id") -> str:
    contract = Contract(
        id="test-contract-uuid",
        name="TEST-CONTRACT-01",
        valid_from=date(2025, 1, 1),
        valid_until=date(2025, 12, 31),
    )
    db.add(contract)
    db.flush()

    tariff = Tariff(
        id="test-tariff-uuid",
        contract_id=contract.id,
        container_size="20FT",
        move_type="IMPORT",
        currency="USD",
        price=1000.00,
        valid_from=date(2025, 1, 1),
        valid_until=date(2025, 6, 30),
        status="DRAFT",
        created_by=creator_id,
    )
    db.add(tariff)
    db.flush()
    return tariff.id


def test_creator_cannot_approve(
    client_creator: TestClient,
    db_session: Session,
):
    """Creator role attempting to approve a tariff (must be rejected with 403)."""
    tariff_id = _setup_tariff_draft(db_session)

    # Submit to PENDING
    client_creator.post(f"/api/v1/tariffs/{tariff_id}/submit")

    # Creator tries to approve -> 403 Forbidden
    r = client_creator.post(f"/api/v1/tariffs/{tariff_id}/approve")
    assert r.status_code == 403


def test_approver_cannot_create_tariff(
    client_approver: TestClient,
):
    """Approver role attempting to create a tariff (must be rejected with 403)."""
    r = client_approver.post("/api/v1/tariffs", json={
        "contract_id": "any-contract-id",
        "container_size": "20FT",
        "move_type": "IMPORT",
        "currency": "USD",
        "price": "1200.00",
        "valid_from": "2025-01-01",
        "valid_until": "2025-06-30",
    })
    assert r.status_code == 403


def test_approver_cannot_approve_own_tariff(
    client_approver: TestClient,
    db_session: Session,
):
    """
    Self-approval check: Approver cannot approve a tariff they created.
    To simulate this, we set the tariff's `created_by` field to match
    the approver's user ID.
    """
    # The seeded approver user ID in conftest is "usr-approver-id"
    tariff_id = _setup_tariff_draft(db_session, creator_id="usr-approver-id")

    # Creator (or admin) submits it, or in DB we mark PENDING
    tariff = db_session.get(Tariff, tariff_id)
    tariff.status = "PENDING"
    db_session.flush()

    # Approver (who is also the creator) tries to approve -> 403 Forbidden
    r = client_approver.post(f"/api/v1/tariffs/{tariff_id}/approve")
    assert r.status_code == 403
    assert "You cannot approve your own tariff" in r.json()["detail"]


def test_viewer_cannot_see_non_approved_tariff(
    client_viewer: TestClient,
    db_session: Session,
):
    """Viewer trying to access a DRAFT or PENDING tariff directly (must return 404)."""
    tariff_id = _setup_tariff_draft(db_session)

    # Viewer queries list
    r = client_viewer.get("/api/v1/tariffs")
    assert r.status_code == 200
    items = r.json()["items"]
    # The draft tariff should not be in the items list
    assert len(items) == 0

    # Viewer queries detail directly -> returns 404 to prevent enumeration leaks
    r = client_viewer.get(f"/api/v1/tariffs/{tariff_id}")
    assert r.status_code == 404
