"""
Dashboard router.

Endpoints:
    GET /dashboard  — Aggregated statistics. Approver role only.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.permissions import require_approver
from app.models.user import User
from app.repositories.contract_repository import ContractRepository
from app.repositories.tariff_repository import TariffRepository
from app.schemas.dashboard import DashboardResponse
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def _get_service(db: Session = Depends(get_db)) -> DashboardService:
    return DashboardService(
        tariff_repo=TariffRepository(db),
        contract_repo=ContractRepository(db),
    )


@router.get(
    "",
    response_model=DashboardResponse,
    status_code=status.HTTP_200_OK,
    summary="Aggregated tariff statistics for the Approver dashboard.",
)
def get_dashboard(
    _current_user: User = Depends(require_approver),
    service: DashboardService = Depends(_get_service),
) -> DashboardResponse:
    """
    Returns aggregated metrics including status counts, move type distribution,
    currency distribution, average APPROVED price, pending approvals list,
    and a recent activity feed.

    Restricted to Approver role only.
    """
    return service.get_dashboard()
