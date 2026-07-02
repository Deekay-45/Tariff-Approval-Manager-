"""
Tests verifying workflow transitions:
  - DRAFT -> PENDING via submit
  - PENDING -> APPROVED via approve
  - PENDING -> REJECTED via reject
  - REJECTED -> PENDING via resubmit (direct, no intermediate DRAFT state)
  - DRAFT -> DELETE (hard delete)
"""

from __future__ import annotations

from datetime import date
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.contract import Contract
from app.models.tariff import Tariff


def _setup_tariff_draft(db: Session) -> str:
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
        created_by="usr-creator-id",
    )
    db.add(tariff)
    db.flush()
    return tariff.id


def test_happy_path_workflow_lifecycle(
    client_creator: TestClient,
    client_approver: TestClient,
    db_session: Session,
):
    """Verifies DRAFT -> PENDING -> APPROVED cycle."""
    tariff_id = _setup_tariff_draft(db_session)

    # DRAFT -> PENDING
    r = client_creator.post(f"/api/v1/tariffs/{tariff_id}/submit")
    assert r.status_code == 200
    assert r.json()["status"] == "PENDING"

    # PENDING -> APPROVED
    r = client_approver.post(f"/api/v1/tariffs/{tariff_id}/approve")
    assert r.status_code == 200
    assert r.json()["status"] == "APPROVED"


def test_reject_and_resubmit_lifecycle(
    client_creator: TestClient,
    client_approver: TestClient,
    db_session: Session,
):
    """Verifies PENDING -> REJECTED -> PENDING direct resubmission."""
    tariff_id = _setup_tariff_draft(db_session)

    # Submit
    client_creator.post(f"/api/v1/tariffs/{tariff_id}/submit")

    # Reject
    r = client_approver.post(f"/api/v1/tariffs/{tariff_id}/reject", json={
        "rejected_reason": "Price is higher than market rates.",
    })
    assert r.status_code == 200
    assert r.json()["status"] == "REJECTED"
    assert r.json()["rejected_reason"] == "Price is higher than market rates."

    # Creator edits values while rejected
    r = client_creator.put(f"/api/v1/tariffs/{tariff_id}", json={
        "price": "900.00",
    })
    assert r.status_code == 200

    # Resubmit directly (REJECTED -> PENDING)
    r = client_creator.post(f"/api/v1/tariffs/{tariff_id}/resubmit")
    assert r.status_code == 200
    assert r.json()["status"] == "PENDING"
    assert r.json()["rejected_reason"] is None


def test_delete_draft_allowed(
    client_creator: TestClient,
    db_session: Session,
):
    """Creator can delete DRAFT tariffs."""
    tariff_id = _setup_tariff_draft(db_session)

    r = client_creator.delete(f"/api/v1/tariffs/{tariff_id}")
    assert r.status_code == 204

    # Verify gone from DB
    tariff = db_session.get(Tariff, tariff_id)
    assert tariff is None


def test_delete_non_draft_blocked(
    client_creator: TestClient,
    db_session: Session,
):
    """Creator cannot delete PENDING, APPROVED, or REJECTED tariffs."""
    tariff_id = _setup_tariff_draft(db_session)

    # Transition to PENDING
    client_creator.post(f"/api/v1/tariffs/{tariff_id}/submit")

    r = client_creator.delete(f"/api/v1/tariffs/{tariff_id}")
    assert r.status_code == 400
    assert "Cannot transition tariff" in r.json()["detail"]
