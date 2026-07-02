"""
Tests verifying Business Rule 1: Contract Validity Containment.
Rule: "A tariff period must always be completely inside its parent contract period. Reject otherwise."
"""

from __future__ import annotations

from datetime import date
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.contract import Contract
from app.models.tariff import Tariff


def _create_test_contract(db: Session, valid_from: date, valid_until: date) -> Contract:
    contract = Contract(
        id="test-contract-uuid",
        name="TEST-CONTRACT-01",
        valid_from=valid_from,
        valid_until=valid_until,
    )
    db.add(contract)
    db.flush()
    return contract


def test_create_tariff_completely_inside_contract(
    client_creator: TestClient,
    db_session: Session,
):
    """Tariff date boundaries fall strictly within the contract range (valid)."""
    _create_test_contract(db_session, date(2025, 1, 1), date(2025, 12, 31))

    r = client_creator.post("/api/v1/tariffs", json={
        "contract_id": "test-contract-uuid",
        "container_size": "20FT",
        "move_type": "IMPORT",
        "currency": "USD",
        "price": "1200.00",
        "valid_from": "2025-02-01",
        "valid_until": "2025-06-30",
    })
    assert r.status_code == 201, r.text
    assert r.json()["status"] == "DRAFT"


def test_create_tariff_exact_match_contract_dates(
    client_creator: TestClient,
    db_session: Session,
):
    """Tariff dates match contract dates exactly (valid, inclusive boundaries)."""
    _create_test_contract(db_session, date(2025, 1, 1), date(2025, 12, 31))

    r = client_creator.post("/api/v1/tariffs", json={
        "contract_id": "test-contract-uuid",
        "container_size": "20FT",
        "move_type": "IMPORT",
        "currency": "USD",
        "price": "1200.00",
        "valid_from": "2025-01-01",
        "valid_until": "2025-12-31",
    })
    assert r.status_code == 201, r.text


def test_create_tariff_exceeds_start_date(
    client_creator: TestClient,
    db_session: Session,
):
    """Tariff start date is before contract start date (invalid)."""
    _create_test_contract(db_session, date(2025, 1, 1), date(2025, 12, 31))

    r = client_creator.post("/api/v1/tariffs", json={
        "contract_id": "test-contract-uuid",
        "container_size": "20FT",
        "move_type": "IMPORT",
        "currency": "USD",
        "price": "1200.00",
        "valid_from": "2024-12-31",
        "valid_until": "2025-06-30",
    })
    assert r.status_code == 400
    assert "Tariff dates must fall inside the contract validity period" in r.json()["detail"]


def test_create_tariff_exceeds_end_date(
    client_creator: TestClient,
    db_session: Session,
):
    """Tariff end date extends beyond contract end date (invalid)."""
    _create_test_contract(db_session, date(2025, 1, 1), date(2025, 12, 31))

    r = client_creator.post("/api/v1/tariffs", json={
        "contract_id": "test-contract-uuid",
        "container_size": "20FT",
        "move_type": "IMPORT",
        "currency": "USD",
        "price": "1200.00",
        "valid_from": "2025-06-01",
        "valid_until": "2026-01-01",
    })
    assert r.status_code == 400
    assert "Tariff dates must fall inside the contract validity period" in r.json()["detail"]


def test_update_tariff_exceeds_boundaries(
    client_creator: TestClient,
    db_session: Session,
):
    """Editing an existing DRAFT to exceed contract dates (invalid)."""
    _create_test_contract(db_session, date(2025, 1, 1), date(2025, 12, 31))

    # Create initially valid
    r = client_creator.post("/api/v1/tariffs", json={
        "contract_id": "test-contract-uuid",
        "container_size": "20FT",
        "move_type": "IMPORT",
        "currency": "USD",
        "price": "1200.00",
        "valid_from": "2025-02-01",
        "valid_until": "2025-06-30",
    })
    tariff_id = r.json()["id"]

    # Try updating valid_until to 2026
    r = client_creator.put(f"/api/v1/tariffs/{tariff_id}", json={
        "valid_until": "2026-01-01",
    })
    assert r.status_code == 400
    assert "Tariff dates must fall inside the contract validity period" in r.json()["detail"]
