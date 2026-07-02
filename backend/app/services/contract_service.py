"""
Contract service — business logic for contract management.

Business rules enforced here:
  - A contract cannot be deleted if it has APPROVED tariffs (prevents
    orphaning active commercial agreements).
  - Updating a contract's dates is allowed, but the service is the correct
    place to add future validations (e.g., checking existing tariffs still
    fit after a date change).

Note: Contract period validation against tariff dates is enforced
in TariffService, not here. The contract service remains agnostic of
tariff-level rules.
"""

from __future__ import annotations

from app.core.exceptions import ConflictError, NotFoundError
from app.core.enums import TariffStatus
from app.models.contract import Contract
from app.repositories.contract_repository import ContractRepository
from app.schemas.contract import (
    ContractCreate,
    ContractResponse,
    ContractUpdate,
    PaginatedResponse,
    PaginationParams,
)

import uuid
from datetime import datetime, timezone


class ContractService:
    """Handles all contract business operations."""

    def __init__(self, contract_repo: ContractRepository) -> None:
        self._repo = contract_repo

    # -----------------------------------------------------------------------
    # Read
    # -----------------------------------------------------------------------

    def list_contracts(
        self,
        params: PaginationParams,
        search: str | None = None,
    ) -> PaginatedResponse[ContractResponse]:
        """
        Return a paginated list of contracts.

        Args:
            params: Pagination parameters.
            search: Optional name filter (substring, case-insensitive).

        Returns:
            Paginated response of ContractResponse objects.
        """
        contracts, total = self._repo.get_paginated(params, search=search)
        items = [ContractResponse.model_validate(c) for c in contracts]
        return PaginatedResponse.build(items, total, params)

    def get_contract(self, contract_id: str) -> ContractResponse:
        """
        Retrieve a single contract by ID.

        Raises:
            NotFoundError: If no contract with the given ID exists.
        """
        contract = self._get_or_404(contract_id)
        return ContractResponse.model_validate(contract)

    # -----------------------------------------------------------------------
    # Write
    # -----------------------------------------------------------------------

    def create_contract(self, data: ContractCreate) -> ContractResponse:
        """
        Create a new contract.

        Args:
            data: Validated ContractCreate payload.

        Returns:
            The created contract as a ContractResponse.
        """
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        contract = Contract(
            id=str(uuid.uuid4()),
            name=data.name,
            valid_from=data.valid_from,
            valid_until=data.valid_until,
            created_at=now,
            updated_at=now,
        )
        created = self._repo.add(contract)
        return ContractResponse.model_validate(created)

    def update_contract(self, contract_id: str, data: ContractUpdate) -> ContractResponse:
        """
        Update a contract's mutable fields.

        Only provided (non-None) fields are applied; unset fields retain
        their current values.

        Args:
            contract_id: UUID of the contract to update.
            data:        Partial update payload.

        Raises:
            NotFoundError: If no contract with the given ID exists.
        """
        contract = self._get_or_404(contract_id)

        if data.name is not None:
            contract.name = data.name
        if data.valid_from is not None:
            contract.valid_from = data.valid_from
        if data.valid_until is not None:
            contract.valid_until = data.valid_until

        contract.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

        self._repo.refresh(contract)
        return ContractResponse.model_validate(contract)

    def delete_contract(self, contract_id: str) -> None:
        """
        Hard-delete a contract.

        The database CASCADE will delete all child tariffs. This is intentional
        — if a contract is deleted, all its tariffs are deleted with it.

        Args:
            contract_id: UUID of the contract to delete.

        Raises:
            NotFoundError:  If no contract with the given ID exists.
            ConflictError:  If the contract has APPROVED tariffs (active
                            commercial agreements cannot be silently destroyed).
        """
        contract = self._get_or_404(contract_id)

        # Guard: do not allow deletion if APPROVED tariffs exist
        approved_count = sum(
            1 for t in contract.tariffs
            if t.status == TariffStatus.APPROVED.value
        )
        if approved_count > 0:
            raise ConflictError(
                f"Cannot delete contract '{contract.name}': it has "
                f"{approved_count} approved tariff(s). Deactivate or "
                "archive approved tariffs before deleting the contract."
            )

        self._repo.delete(contract)

    # -----------------------------------------------------------------------
    # Internal helpers
    # -----------------------------------------------------------------------

    def _get_or_404(self, contract_id: str) -> Contract:
        contract = self._repo.get_by_id(contract_id)
        if contract is None:
            raise NotFoundError("Contract", contract_id)
        return contract
