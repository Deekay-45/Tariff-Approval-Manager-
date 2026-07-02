"""
Pydantic v2 schemas for the Dashboard endpoint.

These schemas represent aggregated read-only statistics returned by
the DashboardService. They are Approver-only.
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class StatusBreakdown(BaseModel):
    """Count of tariffs in each workflow status."""

    DRAFT: int = 0
    PENDING: int = 0
    APPROVED: int = 0
    REJECTED: int = 0


class MoveTypeBreakdown(BaseModel):
    """Count of tariffs grouped by move type (all statuses)."""

    IMPORT: int = 0
    EXPORT: int = 0
    TRANSSHIPMENT: int = 0


class CurrencyBreakdown(BaseModel):
    """Count of tariffs grouped by currency (all statuses)."""

    USD: int = 0
    EUR: int = 0


class PendingApprovalItem(BaseModel):
    """Summary of a single PENDING tariff awaiting the approver's action."""

    id: str
    contract_id: str
    contract_name: str
    container_size: str
    move_type: str
    currency: str
    price: Decimal
    creator_email: str
    created_at: datetime


class RecentActivityItem(BaseModel):
    """Summary of a recently created or updated tariff for the activity feed."""

    id: str
    contract_name: str
    container_size: str
    move_type: str
    status: str
    price: Decimal
    currency: str
    updated_at: datetime


class DashboardResponse(BaseModel):
    """Aggregated dashboard statistics — Approver role only."""

    total_contracts: int = Field(..., description="Total number of contracts in the system.")
    total_tariffs: int = Field(..., description="Total number of tariffs across all statuses.")
    status_breakdown: StatusBreakdown
    move_type_breakdown: MoveTypeBreakdown
    currency_breakdown: CurrencyBreakdown
    average_price: Decimal | None = Field(
        None, description="Average price of all APPROVED tariffs. Null if none exist."
    )
    pending_approvals: list[PendingApprovalItem] = Field(
        default_factory=list,
        description="All tariffs currently awaiting approval.",
    )
    recent_activity: list[RecentActivityItem] = Field(
        default_factory=list,
        description="The 10 most recently updated tariffs across all statuses.",
    )
