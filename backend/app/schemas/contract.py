"""
Pydantic v2 schemas for Contract CRUD operations.

Validation rules enforced here:
  - Contract name is required and bounded in length.
  - valid_from must be strictly before valid_until.
  - Update schema uses optional fields — only provided values are merged.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field, model_validator

T = TypeVar("T")


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------


class ContractCreate(BaseModel):
    """Payload for creating a new contract."""

    name: str = Field(..., min_length=1, max_length=255, description="Unique contract name or reference number.")
    valid_from: date = Field(..., description="Start of contract validity period (inclusive).")
    valid_until: date = Field(..., description="End of contract validity period (inclusive).")

    @model_validator(mode="after")
    def validate_date_range(self) -> "ContractCreate":
        if self.valid_from >= self.valid_until:
            raise ValueError("valid_from must be strictly before valid_until.")
        return self


class ContractUpdate(BaseModel):
    """Payload for updating an existing contract. All fields are optional."""

    name: str | None = Field(None, min_length=1, max_length=255)
    valid_from: date | None = None
    valid_until: date | None = None

    @model_validator(mode="after")
    def validate_date_range(self) -> "ContractUpdate":
        if self.valid_from is not None and self.valid_until is not None:
            if self.valid_from >= self.valid_until:
                raise ValueError("valid_from must be strictly before valid_until.")
        return self


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------


class ContractResponse(BaseModel):
    """Full contract representation returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    valid_from: date
    valid_until: date
    created_at: datetime
    updated_at: datetime


# ---------------------------------------------------------------------------
# Pagination
# ---------------------------------------------------------------------------


class PaginationParams(BaseModel):
    """Common pagination query parameters."""

    page: int = Field(default=1, ge=1, description="1-indexed page number.")
    page_size: int = Field(default=20, ge=1, le=100, description="Number of items per page (max 100).")

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response envelope used by all list endpoints."""

    items: list[T]
    total: int = Field(..., description="Total number of records matching the filter.")
    page: int
    page_size: int
    pages: int = Field(..., description="Total number of pages.")

    @classmethod
    def build(cls, items: list[T], total: int, params: PaginationParams) -> "PaginatedResponse[T]":
        """Factory method for consistent response construction."""
        import math
        pages = math.ceil(total / params.page_size) if total > 0 else 1
        return cls(
            items=items,
            total=total,
            page=params.page,
            page_size=params.page_size,
            pages=pages,
        )
