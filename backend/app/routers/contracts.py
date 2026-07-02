"""
Contracts router.

Endpoints:
    GET    /contracts           — List all contracts (paginated, searchable).
    GET    /contracts/{id}      — Get a single contract by ID.
    POST   /contracts           — Create a new contract.
    PUT    /contracts/{id}      — Update a contract.
    DELETE /contracts/{id}      — Delete a contract (no APPROVED tariffs allowed).

Permission matrix:
    GET (list/detail)  — All authenticated roles (CREATOR, APPROVER, VIEWER)
    POST / PUT         — CREATOR and APPROVER only
    DELETE             — CREATOR and APPROVER only

Note: Viewer can see all contracts (not restricted to APPROVED-contract-only,
per the confirmed requirement: "Viewer can view all contracts").
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.permissions import require_authenticated, require_creator_or_approver
from app.models.user import User
from app.repositories.contract_repository import ContractRepository
from app.schemas.contract import (
    ContractCreate,
    ContractResponse,
    ContractUpdate,
    PaginatedResponse,
    PaginationParams,
)
from app.services.contract_service import ContractService

router = APIRouter(prefix="/contracts", tags=["Contracts"])


def _get_service(db: Session = Depends(get_db)) -> ContractService:
    """Build and return a ContractService with its dependencies injected."""
    return ContractService(ContractRepository(db))


@router.get(
    "",
    response_model=PaginatedResponse[ContractResponse],
    status_code=status.HTTP_200_OK,
    summary="List all contracts with optional search and pagination.",
)
def list_contracts(
    page: int = Query(default=1, ge=1, description="Page number (1-indexed)."),
    page_size: int = Query(default=20, ge=1, le=100, description="Records per page."),
    search: str | None = Query(default=None, description="Filter by contract name (case-insensitive substring)."),
    _current_user: User = Depends(require_authenticated),
    service: ContractService = Depends(_get_service),
) -> PaginatedResponse[ContractResponse]:
    params = PaginationParams(page=page, page_size=page_size)
    return service.list_contracts(params, search=search)


@router.get(
    "/{contract_id}",
    response_model=ContractResponse,
    status_code=status.HTTP_200_OK,
    summary="Retrieve a single contract by ID.",
)
def get_contract(
    contract_id: str,
    _current_user: User = Depends(require_authenticated),
    service: ContractService = Depends(_get_service),
) -> ContractResponse:
    return service.get_contract(contract_id)


@router.post(
    "",
    response_model=ContractResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new contract.",
)
def create_contract(
    payload: ContractCreate,
    _current_user: User = Depends(require_creator_or_approver),
    service: ContractService = Depends(_get_service),
) -> ContractResponse:
    return service.create_contract(payload)


@router.put(
    "/{contract_id}",
    response_model=ContractResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a contract's name or validity period.",
)
def update_contract(
    contract_id: str,
    payload: ContractUpdate,
    _current_user: User = Depends(require_creator_or_approver),
    service: ContractService = Depends(_get_service),
) -> ContractResponse:
    return service.update_contract(contract_id, payload)


@router.delete(
    "/{contract_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a contract (only if it has no APPROVED tariffs).",
)
def delete_contract(
    contract_id: str,
    _current_user: User = Depends(require_creator_or_approver),
    service: ContractService = Depends(_get_service),
) -> None:
    service.delete_contract(contract_id)
