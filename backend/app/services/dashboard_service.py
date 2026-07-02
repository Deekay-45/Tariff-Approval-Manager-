"""
Dashboard service — aggregated statistics for the Approver dashboard.

All data is read-only. No business rules are enforced here beyond
access control (which is handled by the router's permission dependency).
"""

from __future__ import annotations

from decimal import Decimal

from app.repositories.contract_repository import ContractRepository
from app.repositories.tariff_repository import TariffRepository
from app.schemas.dashboard import (
    CurrencyBreakdown,
    DashboardResponse,
    MoveTypeBreakdown,
    PendingApprovalItem,
    RecentActivityItem,
    StatusBreakdown,
)


class DashboardService:
    """Aggregates statistics for the Approver dashboard view."""

    def __init__(
        self,
        tariff_repo: TariffRepository,
        contract_repo: ContractRepository,
    ) -> None:
        self._tariff_repo = tariff_repo
        self._contract_repo = contract_repo

    def get_dashboard(self) -> DashboardResponse:
        """
        Compute and return all dashboard statistics.

        Executes multiple focused queries against the repository layer.
        Each query is intentionally separate and readable rather than
        combined into a single complex query — maintainability over
        micro-optimization at this scale.

        Returns:
            DashboardResponse with all aggregated metrics.
        """
        # Aggregate counts
        _, total_contracts = self._contract_repo.get_paginated(
            params=_UnboundedPage(), search=None
        )
        status_counts = self._tariff_repo.count_by_status()
        move_type_counts = self._tariff_repo.count_by_move_type()
        currency_counts = self._tariff_repo.count_by_currency()
        avg_price = self._tariff_repo.average_approved_price()

        total_tariffs = sum(status_counts.values())

        # Pending approvals list
        pending_tariffs = self._tariff_repo.get_pending_for_dashboard()
        pending_items = [
            PendingApprovalItem(
                id=t.id,
                contract_id=t.contract_id,
                contract_name=t.contract.name if t.contract else "",
                container_size=t.container_size,
                move_type=t.move_type,
                currency=t.currency,
                price=t.price,
                creator_email=t.creator.email if t.creator else "",
                created_at=t.created_at,
            )
            for t in pending_tariffs
        ]

        # Recent activity feed (last 10 updated tariffs)
        recent_tariffs = self._tariff_repo.get_recent(limit=10)
        recent_items = [
            RecentActivityItem(
                id=t.id,
                contract_name=t.contract.name if t.contract else "",
                container_size=t.container_size,
                move_type=t.move_type,
                status=t.status,
                price=t.price,
                currency=t.currency,
                updated_at=t.updated_at,
            )
            for t in recent_tariffs
        ]

        return DashboardResponse(
            total_contracts=total_contracts,
            total_tariffs=total_tariffs,
            status_breakdown=StatusBreakdown(
                DRAFT=status_counts.get("DRAFT", 0),
                PENDING=status_counts.get("PENDING", 0),
                APPROVED=status_counts.get("APPROVED", 0),
                REJECTED=status_counts.get("REJECTED", 0),
            ),
            move_type_breakdown=MoveTypeBreakdown(
                IMPORT=move_type_counts.get("IMPORT", 0),
                EXPORT=move_type_counts.get("EXPORT", 0),
                TRANSSHIPMENT=move_type_counts.get("TRANSSHIPMENT", 0),
            ),
            currency_breakdown=CurrencyBreakdown(
                USD=currency_counts.get("USD", 0),
                EUR=currency_counts.get("EUR", 0),
            ),
            average_price=Decimal(str(round(avg_price, 2))) if avg_price is not None else None,
            pending_approvals=pending_items,
            recent_activity=recent_items,
        )


class _UnboundedPage:
    """Minimal pagination shim for count-only queries that need all records."""
    page = 1
    page_size = 999_999
    offset = 0
