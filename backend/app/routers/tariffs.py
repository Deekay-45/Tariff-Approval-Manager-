"""
Tariffs router.

Endpoints:
    GET    /tariffs                   — List tariffs (filtered, paginated, sorted).
    GET    /tariffs/{id}              — Get a single tariff.
    POST   /tariffs                   — Create a DRAFT tariff.
    PUT    /tariffs/{id}              — Update a DRAFT or REJECTED tariff.
    DELETE /tariffs/{id}              — Delete a DRAFT tariff only.

Workflow:
    POST   /tariffs/{id}/submit       — DRAFT → PENDING (Creator only)
    POST   /tariffs/{id}/approve      — PENDING → APPROVED (Approver only)
    POST   /tariffs/{id}/reject       — PENDING → REJECTED (Approver only)
    POST   /tariffs/{id}/resubmit     — REJECTED → PENDING (Creator only)

Permission matrix (server-enforced via Depends):
    GET (list/detail)  — All authenticated roles
    POST (create)      — CREATOR only
    PUT (update)       — CREATOR only
    DELETE             — CREATOR only
    /submit            — CREATOR only
    /approve           — APPROVER only
    /reject            — APPROVER only
    /resubmit          — CREATOR only

Route handlers contain ZERO business logic — all rules are in TariffService.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.enums import ContainerSize, Currency, MoveType, TariffStatus
from app.database.session import get_db
from app.dependencies.permissions import (
    require_approver,
    require_authenticated,
    require_creator,
)
from app.models.user import User
from app.repositories.contract_repository import ContractRepository
from app.repositories.tariff_repository import TariffRepository
from app.schemas.contract import PaginatedResponse, PaginationParams
from app.schemas.tariff import (
    RejectRequest,
    TariffCreate,
    TariffFilterParams,
    TariffResponse,
    TariffUpdate,
)
from app.services.tariff_service import TariffService

router = APIRouter(prefix="/tariffs", tags=["Tariffs"])


def _get_service(db: Session = Depends(get_db)) -> TariffService:
    """Construct TariffService with its required repository dependencies."""
    return TariffService(
        tariff_repo=TariffRepository(db),
        contract_repo=ContractRepository(db),
    )


# ---------------------------------------------------------------------------
# Read endpoints
# ---------------------------------------------------------------------------


@router.get(
    "",
    response_model=PaginatedResponse[TariffResponse],
    status_code=status.HTTP_200_OK,
    summary="List tariffs with filtering, sorting, and pagination.",
)
def list_tariffs(
    # Pagination
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    # Filters
    filter_status: TariffStatus | None = Query(default=None, alias="status"),
    filter_contract_id: str | None = Query(default=None, alias="contract_id"),
    filter_move_type: MoveType | None = Query(default=None, alias="move_type"),
    filter_currency: Currency | None = Query(default=None, alias="currency"),
    filter_container_size: ContainerSize | None = Query(default=None, alias="container_size"),
    # Sorting
    sort_by: str = Query(default="created_at"),
    sort_order: str = Query(default="desc", pattern="^(asc|desc)$"),
    # Auth
    current_user: User = Depends(require_authenticated),
    service: TariffService = Depends(_get_service),
) -> PaginatedResponse[TariffResponse]:
    params = PaginationParams(page=page, page_size=page_size)
    filters = TariffFilterParams(
        status=filter_status,
        contract_id=filter_contract_id,
        move_type=filter_move_type,
        currency=filter_currency,
        container_size=filter_container_size,
        sort_by=sort_by,
        sort_order=sort_order,  # type: ignore[arg-type]
    )
    return service.list_tariffs(params, filters, current_user)


@router.get(
    "/{tariff_id}",
    response_model=TariffResponse,
    status_code=status.HTTP_200_OK,
    summary="Retrieve a single tariff by ID.",
)
def get_tariff(
    tariff_id: str,
    current_user: User = Depends(require_authenticated),
    service: TariffService = Depends(_get_service),
) -> TariffResponse:
    return service.get_tariff(tariff_id, current_user)


# ---------------------------------------------------------------------------
# Write endpoints
# ---------------------------------------------------------------------------


@router.post(
    "",
    response_model=TariffResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new tariff in DRAFT status. Creator only.",
)
def create_tariff(
    payload: TariffCreate,
    current_user: User = Depends(require_creator),
    service: TariffService = Depends(_get_service),
) -> TariffResponse:
    return service.create_tariff(payload, current_user)


@router.put(
    "/{tariff_id}",
    response_model=TariffResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a DRAFT or REJECTED tariff. Creator only.",
)
def update_tariff(
    tariff_id: str,
    payload: TariffUpdate,
    current_user: User = Depends(require_creator),
    service: TariffService = Depends(_get_service),
) -> TariffResponse:
    return service.update_tariff(tariff_id, payload, current_user)


@router.delete(
    "/{tariff_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a DRAFT tariff. Creator only.",
)
def delete_tariff(
    tariff_id: str,
    current_user: User = Depends(require_creator),
    service: TariffService = Depends(_get_service),
) -> None:
    service.delete_tariff(tariff_id, current_user)


# ---------------------------------------------------------------------------
# Workflow action endpoints
# ---------------------------------------------------------------------------


@router.post(
    "/{tariff_id}/submit",
    response_model=TariffResponse,
    status_code=status.HTTP_200_OK,
    summary="Submit a DRAFT tariff for approval (DRAFT → PENDING). Creator only.",
)
def submit_tariff(
    tariff_id: str,
    current_user: User = Depends(require_creator),
    service: TariffService = Depends(_get_service),
) -> TariffResponse:
    return service.submit_tariff(tariff_id, current_user)


@router.post(
    "/{tariff_id}/approve",
    response_model=TariffResponse,
    status_code=status.HTTP_200_OK,
    summary="Approve a PENDING tariff (PENDING → APPROVED). Approver only.",
)
def approve_tariff(
    tariff_id: str,
    current_user: User = Depends(require_approver),
    service: TariffService = Depends(_get_service),
) -> TariffResponse:
    return service.approve_tariff(tariff_id, current_user)


@router.post(
    "/{tariff_id}/reject",
    response_model=TariffResponse,
    status_code=status.HTTP_200_OK,
    summary="Reject a PENDING tariff (PENDING → REJECTED). Approver only.",
)
def reject_tariff(
    tariff_id: str,
    payload: RejectRequest,
    current_user: User = Depends(require_approver),
    service: TariffService = Depends(_get_service),
) -> TariffResponse:
    return service.reject_tariff(tariff_id, payload, current_user)


@router.post(
    "/{tariff_id}/resubmit",
    response_model=TariffResponse,
    status_code=status.HTTP_200_OK,
    summary="Resubmit a REJECTED tariff for re-review (REJECTED → PENDING). Creator only.",
)
def resubmit_tariff(
    tariff_id: str,
    current_user: User = Depends(require_creator),
    service: TariffService = Depends(_get_service),
) -> TariffResponse:
    return service.resubmit_tariff(tariff_id, current_user)
