"""
Pydantic v2 schemas for Tariff CRUD, workflow actions, and filtering.

Request validation mirrors business rules at the schema layer:
  - valid_from must be before valid_until (date sanity check).
  - price must be positive.
  - price is stored as Decimal to avoid floating-point rounding errors.

Note: Business rule validation (contract period, overlap) is NOT done here —
that belongs exclusively in the service layer.
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.core.enums import ContainerSize, Currency, MoveType, TariffStatus

# Columns that are allowed as sort targets — prevents SQL injection via
# dynamic ORDER BY clauses in the repository layer.
ALLOWED_SORT_COLUMNS: frozenset[str] = frozenset(
    {"created_at", "updated_at", "valid_from", "valid_until", "price", "status"}
)


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------


class TariffCreate(BaseModel):
    """
    Payload for creating a new tariff in DRAFT status.

    Note: contract_id is required on creation and cannot be changed afterwards.
    """

    contract_id: str = Field(..., description="UUID of the parent contract.")
    container_size: ContainerSize
    move_type: MoveType
    currency: Currency
    price: Decimal = Field(..., gt=Decimal("0"), decimal_places=2, description="Tariff rate (must be positive).")
    valid_from: date = Field(..., description="Start of tariff validity period (inclusive).")
    valid_until: date = Field(..., description="End of tariff validity period (inclusive).")

    @model_validator(mode="after")
    def validate_date_range(self) -> "TariffCreate":
        if self.valid_from >= self.valid_until:
            raise ValueError("valid_from must be strictly before valid_until.")
        return self


class TariffUpdate(BaseModel):
    """
    Payload for updating a DRAFT or REJECTED tariff.

    contract_id is intentionally excluded — moving a tariff between contracts
    is not a supported operation and would invalidate period validation.
    All fields are optional; only provided fields are updated.
    """

    container_size: ContainerSize | None = None
    move_type: MoveType | None = None
    currency: Currency | None = None
    price: Decimal | None = Field(None, gt=Decimal("0"), decimal_places=2)
    valid_from: date | None = None
    valid_until: date | None = None

    @model_validator(mode="after")
    def validate_date_range(self) -> "TariffUpdate":
        if self.valid_from is not None and self.valid_until is not None:
            if self.valid_from >= self.valid_until:
                raise ValueError("valid_from must be strictly before valid_until.")
        return self


class RejectRequest(BaseModel):
    """Payload for the reject workflow action. Reason is required."""

    rejected_reason: str = Field(
        ...,
        min_length=10,
        max_length=1000,
        description="Human-readable explanation of why this tariff was rejected.",
    )


# ---------------------------------------------------------------------------
# Filter and sort parameters
# ---------------------------------------------------------------------------


class TariffFilterParams(BaseModel):
    """
    Query parameters for filtering and sorting the tariff list.

    Applied in the service layer; the VIEWER role override (force status=APPROVED)
    is enforced in the service, not here.
    """

    status: TariffStatus | None = Field(None, description="Filter by workflow status.")
    contract_id: str | None = Field(None, description="Filter by parent contract UUID.")
    move_type: MoveType | None = Field(None, description="Filter by move type.")
    currency: Currency | None = Field(None, description="Filter by currency.")
    container_size: ContainerSize | None = Field(None, description="Filter by container size.")
    sort_by: str = Field(default="created_at", description=f"Sort column. Allowed: {sorted(ALLOWED_SORT_COLUMNS)}")
    sort_order: Literal["asc", "desc"] = Field(default="desc", description="Sort direction.")

    @field_validator("sort_by")
    @classmethod
    def validate_sort_column(cls, v: str) -> str:
        if v not in ALLOWED_SORT_COLUMNS:
            raise ValueError(
                f"'{v}' is not a valid sort column. "
                f"Allowed values: {sorted(ALLOWED_SORT_COLUMNS)}"
            )
        return v


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------


class TariffResponse(BaseModel):
    """
    Full tariff representation returned by the API.

    Includes denormalized fields (creator_email, approver_email, contract_name)
    to avoid N+1 round-trips from the frontend. These are populated by the
    service layer after eagerly loading ORM relationships.
    """

    model_config = ConfigDict(from_attributes=True)

    id: str
    contract_id: str
    container_size: ContainerSize
    move_type: MoveType
    currency: Currency
    price: Decimal
    valid_from: date
    valid_until: date
    status: TariffStatus
    rejected_reason: str | None
    created_by: str
    approved_by: str | None

    # Denormalized display fields — populated by service, not ORM directly
    creator_email: str | None = None
    approver_email: str | None = None
    contract_name: str | None = None

    created_at: datetime
    updated_at: datetime
