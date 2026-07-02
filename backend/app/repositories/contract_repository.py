"""
Contract repository — database access for the Contract model.

Supports:
  - Paginated listing with optional name search
  - Count query for pagination metadata
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.contract import Contract
from app.repositories.base import BaseRepository
from app.schemas.contract import PaginationParams


class ContractRepository(BaseRepository[Contract]):
    """Data access layer for Contract records."""

    def __init__(self, db: Session) -> None:
        super().__init__(Contract, db)

    def get_paginated(
        self,
        params: PaginationParams,
        search: str | None = None,
    ) -> tuple[list[Contract], int]:
        """
        Return a paginated list of contracts with optional name search.

        Args:
            params:  Pagination parameters (page, page_size).
            search:  Optional substring to filter on contract name (case-insensitive).

        Returns:
            Tuple of (records for this page, total matching count).
        """
        query = self.db.query(Contract)

        if search:
            query = query.filter(Contract.name.ilike(f"%{search}%"))

        total: int = query.count()
        records = (
            query
            .order_by(Contract.created_at.desc())
            .offset(params.offset)
            .limit(params.page_size)
            .all()
        )
        return records, total
