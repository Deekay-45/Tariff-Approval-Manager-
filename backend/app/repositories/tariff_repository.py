"""
Tariff repository — database access for the Tariff model.

Critical query: get_approved_overlapping
  Implements the inclusive-boundary overlap check defined in Business Rules 2–5.
  This query uses the composite index ix_tariffs_overlap_check for performance.

Overlap condition (both boundaries inclusive):
    existing.valid_from <= new.valid_until
    AND
    existing.valid_until >= new.valid_from

Example validation (Rule 4):
    A: 01 Jan → 30 Jun
    B: 30 Jun → 31 Dec
    01 Jan <= 31 Dec ✓  AND  30 Jun >= 30 Jun ✓  →  OVERLAP (correctly rejected)
"""

from __future__ import annotations

from datetime import date

from sqlalchemy import asc, desc
from sqlalchemy.orm import Session, joinedload

from app.core.enums import TariffStatus
from app.models.contract import Contract
from app.models.tariff import Tariff
from app.models.user import User
from app.repositories.base import BaseRepository
from app.schemas.contract import PaginationParams
from app.schemas.tariff import TariffFilterParams


class TariffRepository(BaseRepository[Tariff]):
    """Data access layer for Tariff records."""

    def __init__(self, db: Session) -> None:
        super().__init__(Tariff, db)

    # -----------------------------------------------------------------------
    # Read operations
    # -----------------------------------------------------------------------

    def get_by_id_with_relations(self, tariff_id: str) -> Tariff | None:
        """
        Fetch a tariff by ID with all relationships eagerly loaded.

        Eagerly loads: contract, creator (User), approver (User).
        This prevents N+1 queries when the service accesses related objects.
        """
        return (
            self.db.query(Tariff)
            .options(
                joinedload(Tariff.contract),
                joinedload(Tariff.creator),
                joinedload(Tariff.approver),
            )
            .filter(Tariff.id == tariff_id)
            .first()
        )

    def get_paginated(
        self,
        params: PaginationParams,
        filters: TariffFilterParams,
        force_status: TariffStatus | None = None,
    ) -> tuple[list[Tariff], int]:
        """
        Return a paginated, filtered, sorted list of tariffs.

        Args:
            params:       Pagination parameters.
            filters:      Client-provided filters (status, contract, move_type, etc.).
            force_status: When set (e.g., for VIEWER role), overrides the status filter
                          unconditionally. Applied in the service layer by passing
                          TariffStatus.APPROVED here.

        Returns:
            Tuple of (records for this page, total matching count).
        """
        query = (
            self.db.query(Tariff)
            .options(
                joinedload(Tariff.contract),
                joinedload(Tariff.creator),
                joinedload(Tariff.approver),
            )
        )

        # Apply forced status override (VIEWER role restriction)
        effective_status = force_status if force_status is not None else filters.status
        if effective_status is not None:
            query = query.filter(Tariff.status == effective_status.value)

        if filters.contract_id:
            query = query.filter(Tariff.contract_id == filters.contract_id)

        if filters.move_type:
            query = query.filter(Tariff.move_type == filters.move_type.value)

        if filters.currency:
            query = query.filter(Tariff.currency == filters.currency.value)

        if filters.container_size:
            query = query.filter(Tariff.container_size == filters.container_size.value)

        # Apply sorting (sort_by is pre-validated against ALLOWED_SORT_COLUMNS)
        sort_column = getattr(Tariff, filters.sort_by, Tariff.created_at)
        sort_fn = asc if filters.sort_order == "asc" else desc
        query = query.order_by(sort_fn(sort_column))

        total: int = query.count()
        records = query.offset(params.offset).limit(params.page_size).all()

        return records, total

    def get_pending_for_dashboard(self) -> list[Tariff]:
        """
        Return all PENDING tariffs with eager-loaded relations.
        Used exclusively by the dashboard service.
        """
        return (
            self.db.query(Tariff)
            .options(
                joinedload(Tariff.contract),
                joinedload(Tariff.creator),
            )
            .filter(Tariff.status == TariffStatus.PENDING.value)
            .order_by(Tariff.created_at.asc())
            .all()
        )

    def get_recent(self, limit: int = 10) -> list[Tariff]:
        """Return the most recently updated tariffs for the activity feed."""
        return (
            self.db.query(Tariff)
            .options(joinedload(Tariff.contract))
            .order_by(Tariff.updated_at.desc())
            .limit(limit)
            .all()
        )

    # -----------------------------------------------------------------------
    # Overlap validation query (Business Rules 2–5)
    # -----------------------------------------------------------------------

    def get_approved_overlapping(
        self,
        contract_id: str,
        container_size: str,
        move_type: str,
        valid_from: date,
        valid_until: date,
        exclude_tariff_id: str | None = None,
    ) -> list[Tariff]:
        """
        Find APPROVED tariffs that overlap with the given date range.

        Overlap is defined with inclusive boundaries (Rule 4):
            existing.valid_from <= new.valid_until
            AND existing.valid_until >= new.valid_from

        This query is scoped to the same contract, container size, and move type
        as required by Business Rules 3 and 5.

        Args:
            contract_id:       The parent contract to scope the search.
            container_size:    Must match exactly (e.g., "20FT").
            move_type:         Must match exactly (e.g., "IMPORT").
            valid_from:        Start of the candidate tariff's period (inclusive).
            valid_until:       End of the candidate tariff's period (inclusive).
            exclude_tariff_id: Exclude this tariff ID from results (used when
                               checking a tariff against itself is irrelevant,
                               e.g., if re-approving after an edit).

        Returns:
            List of conflicting APPROVED tariffs. Empty list = no overlap.
        """
        query = (
            self.db.query(Tariff)
            .filter(
                Tariff.contract_id == contract_id,
                Tariff.container_size == container_size,
                Tariff.move_type == move_type,
                Tariff.status == TariffStatus.APPROVED.value,
                # Inclusive-boundary overlap condition
                Tariff.valid_from <= valid_until,
                Tariff.valid_until >= valid_from,
            )
        )

        if exclude_tariff_id:
            query = query.filter(Tariff.id != exclude_tariff_id)

        return query.all()

    # -----------------------------------------------------------------------
    # Aggregation queries (used by dashboard service)
    # -----------------------------------------------------------------------

    def count_by_status(self) -> dict[str, int]:
        """Return a mapping of status → count across all tariffs."""
        from sqlalchemy import func
        rows = (
            self.db.query(Tariff.status, func.count(Tariff.id))
            .group_by(Tariff.status)
            .all()
        )
        return {status: count for status, count in rows}

    def count_by_move_type(self) -> dict[str, int]:
        """Return a mapping of move_type → count across all tariffs."""
        from sqlalchemy import func
        rows = (
            self.db.query(Tariff.move_type, func.count(Tariff.id))
            .group_by(Tariff.move_type)
            .all()
        )
        return {move_type: count for move_type, count in rows}

    def count_by_currency(self) -> dict[str, int]:
        """Return a mapping of currency → count across all tariffs."""
        from sqlalchemy import func
        rows = (
            self.db.query(Tariff.currency, func.count(Tariff.id))
            .group_by(Tariff.currency)
            .all()
        )
        return {currency: count for currency, count in rows}

    def average_approved_price(self) -> float | None:
        """Return the average price of all APPROVED tariffs, or None if none exist."""
        from sqlalchemy import func
        result = (
            self.db.query(func.avg(Tariff.price))
            .filter(Tariff.status == TariffStatus.APPROVED.value)
            .scalar()
        )
        return float(result) if result is not None else None
