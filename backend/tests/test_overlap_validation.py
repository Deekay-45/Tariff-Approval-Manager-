"""
Tests verifying Business Rules 2–5: Overlap Validation.
Rules:
  - Overlap check only applies to APPROVED tariffs.
  - Overlap scope: same contract, container size, and move type.
  - Boundary dates are inclusive (inclusive boundary intersection).
  - Overlap check fires during APPROVAL, not creation.
"""

from __future__ import annotations

from datetime import date
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.contract import Contract
from app.models.tariff import Tariff
from app.core.enums import TariffStatus


def _setup_contract_and_approved_tariff(
    db: Session,
    valid_from: date,
    valid_until: date,
) -> Contract:
    contract = Contract(
        id="test-contract-uuid",
        name="TEST-CONTRACT-01",
        valid_from=date(2025, 1, 1),
        valid_until=date(2025, 12, 31),
    )
    db.add(contract)
    db.flush()

    approved_tariff = Tariff(
        id="approved-tariff-uuid",
        contract_id=contract.id,
        container_size="20FT",
        move_type="IMPORT",
        currency="USD",
        price=1000.00,
        valid_from=valid_from,
        valid_until=valid_until,
        status=TariffStatus.APPROVED.value,
        created_by="usr-creator-id",
    )
    db.add(approved_tariff)
    db.flush()
    return contract


def test_overlap_rejected_at_approval_time(
    client_creator: TestClient,
    client_approver: TestClient,
    db_session: Session,
):
    """
    Overlapping tariff is successfully created as DRAFT, but fails
    at approval validation.
    """
    # Approved tariff: Jan 1 -> Jun 30
    _setup_contract_and_approved_tariff(db_session, date(2025, 1, 1), date(2025, 6, 30))

    # Creator creates overlapping tariff: Jun 1 -> Dec 31 (overlaps Jun)
    r = client_creator.post("/api/v1/tariffs", json={
        "contract_id": "test-contract-uuid",
        "container_size": "20FT",
        "move_type": "IMPORT",
        "currency": "USD",
        "price": "1500.00",
        "valid_from": "2025-06-01",
        "valid_until": "2025-12-31",
    })
    assert r.status_code == 201, "Creation of overlapping DRAFT should succeed (Rule 5)"
    tariff_id = r.json()["id"]

    # Submit
    r = client_creator.post(f"/api/v1/tariffs/{tariff_id}/submit")
    assert r.status_code == 200

    # Approver attempts approval -> Should fail overlap validation
    r = client_approver.post(f"/api/v1/tariffs/{tariff_id}/approve")
    assert r.status_code == 400
    assert "overlaps with an already approved tariff" in r.json()["detail"]


def test_boundary_overlap_inclusive(
    client_creator: TestClient,
    client_approver: TestClient,
    db_session: Session,
):
    """
    Inclusive boundary dates must trigger overlap validation.
    Tariff A: Jan 1 -> Jun 30
    Tariff B: Jun 30 -> Dec 31
    Result: Jun 30 is overlapping, reject.
    """
    _setup_contract_and_approved_tariff(db_session, date(2025, 1, 1), date(2025, 6, 30))

    r = client_creator.post("/api/v1/tariffs", json={
        "contract_id": "test-contract-uuid",
        "container_size": "20FT",
        "move_type": "IMPORT",
        "currency": "USD",
        "price": "1500.00",
        "valid_from": "2025-06-30", # Boundary date matches approved tariff's end date
        "valid_until": "2025-12-31",
    })
    assert r.status_code == 201
    tariff_id = r.json()["id"]

    client_creator.post(f"/api/v1/tariffs/{tariff_id}/submit")
    r = client_approver.post(f"/api/v1/tariffs/{tariff_id}/approve")

    assert r.status_code == 400
    assert "overlaps with an already approved tariff" in r.json()["detail"]


def test_no_overlap_different_size(
    client_creator: TestClient,
    client_approver: TestClient,
    db_session: Session,
):
    """Overlapping dates are allowed if container size is different (Rule 3)."""
    _setup_contract_and_approved_tariff(db_session, date(2025, 1, 1), date(2025, 6, 30))

    r = client_creator.post("/api/v1/tariffs", json={
        "contract_id": "test-contract-uuid",
        "container_size": "40FT", # Different size (approved is 20FT)
        "move_type": "IMPORT",
        "currency": "USD",
        "price": "1500.00",
        "valid_from": "2025-06-01",
        "valid_until": "2025-12-31",
    })
    tariff_id = r.json()["id"]

    client_creator.post(f"/api/v1/tariffs/{tariff_id}/submit")
    r = client_approver.post(f"/api/v1/tariffs/{tariff_id}/approve")

    assert r.status_code == 200, r.text
    assert r.json()["status"] == "APPROVED"


def test_no_overlap_different_move_type(
    client_creator: TestClient,
    client_approver: TestClient,
    db_session: Session,
):
    """Overlapping dates are allowed if move type is different (Rule 3)."""
    _setup_contract_and_approved_tariff(db_session, date(2025, 1, 1), date(2025, 6, 30))

    r = client_creator.post("/api/v1/tariffs", json={
        "contract_id": "test-contract-uuid",
        "container_size": "20FT",
        "move_type": "EXPORT", # Different move type (approved is IMPORT)
        "currency": "USD",
        "price": "1500.00",
        "valid_from": "2025-06-01",
        "valid_until": "2025-12-31",
    })
    tariff_id = r.json()["id"]

    client_creator.post(f"/api/v1/tariffs/{tariff_id}/submit")
    r = client_approver.post(f"/api/v1/tariffs/{tariff_id}/approve")

    assert r.status_code == 200, r.text
    assert r.json()["status"] == "APPROVED"
