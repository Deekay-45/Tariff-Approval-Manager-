"""
Tariff service — ALL tariff business logic lives here.

This is the core of the application. Every business rule, every workflow
transition, and every permission check is implemented in this class.
Route handlers are not permitted to make any business decisions.

Business Rules Implemented
--------------------------
Rule 1  [_assert_within_contract_period]
        A tariff's validity period must be completely inside its parent
        contract's validity period.

Rule 2  [approve]
        Overlap validation only applies to APPROVED tariffs. DRAFT and
        PENDING tariffs may overlap freely.

Rule 3  [_assert_no_approved_overlap]
        Overlap comparison is scoped to the same:
          - contract
          - container size
          - move type

Rule 4  [TariffRepository.get_approved_overlapping]
        Boundary dates are inclusive.
        Test: A(01 Jan–30 Jun) overlaps B(30 Jun–31 Dec) → REJECTED.

Rule 5  [approve]
        Overlap validation occurs ONLY during the APPROVE action,
        not during draft creation or editing.

Rule 6  [create_tariff, update_tariff, delete_tariff, submit_tariff]
        Creator can: create DRAFT, edit DRAFT, submit DRAFT, edit REJECTED,
        resubmit REJECTED.
        Creator cannot: approve, reject.
        (Permission dependencies enforce the role; service enforces the status.)

Rule 7  [approve]
        Approver can: approve PENDING, reject PENDING.
        Approver cannot: approve their own tariff (SelfApprovalError).

Rule 8  [list_tariffs]
        Viewer sees only APPROVED tariffs; status filter is forced.

Workflow Transitions
--------------------
DRAFT     → PENDING    via submit()
PENDING   → APPROVED   via approve()
PENDING   → REJECTED   via reject()
REJECTED  → PENDING    via resubmit()  [direct, no intermediate DRAFT]
DRAFT     → DELETE     via delete()
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from app.core.enums import TariffStatus, UserRole
from app.core.exceptions import (
    BusinessRuleError,
    ContractPeriodError,
    InvalidTransitionError,
    NotFoundError,
    PermissionDeniedError,
    SelfApprovalError,
    TariffOverlapError,
)
from app.models.tariff import Tariff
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


class TariffService:
    """
    Orchestrates all tariff operations and enforces every business rule.

    Dependencies are injected to enable unit testing without a live database.
    """

    def __init__(
        self,
        tariff_repo: TariffRepository,
        contract_repo: ContractRepository,
    ) -> None:
        self._tariff_repo = tariff_repo
        self._contract_repo = contract_repo

    # =========================================================================
    # Read operations
    # =========================================================================

    def list_tariffs(
        self,
        params: PaginationParams,
        filters: TariffFilterParams,
        current_user: User,
    ) -> PaginatedResponse[TariffResponse]:
        """
        Return a paginated, filtered list of tariffs.

        Business Rule 8 — VIEWER role: the status filter is overridden to
        APPROVED unconditionally, regardless of what the client requested.
        This is enforced here in the service, not in the router.

        Args:
            params:       Pagination parameters.
            filters:      Client-provided filter/sort parameters.
            current_user: The authenticated user (used for role filtering).

        Returns:
            Paginated response of TariffResponse objects.
        """
        force_status = (
            TariffStatus.APPROVED
            if current_user.role_enum == UserRole.VIEWER
            else None
        )

        tariffs, total = self._tariff_repo.get_paginated(
            params=params,
            filters=filters,
            force_status=force_status,
        )

        items = [self._to_response(t) for t in tariffs]
        return PaginatedResponse.build(items, total, params)

    def get_tariff(self, tariff_id: str, current_user: User) -> TariffResponse:
        """
        Retrieve a single tariff by ID.

        Business Rule 8 — VIEWER role: only APPROVED tariffs are accessible.

        Args:
            tariff_id:    UUID of the tariff to retrieve.
            current_user: The authenticated user.

        Raises:
            NotFoundError: If the tariff does not exist, or if a VIEWER
                           attempts to access a non-APPROVED tariff.
        """
        tariff = self._get_tariff_or_404(tariff_id)

        if (
            current_user.role_enum == UserRole.VIEWER
            and tariff.status != TariffStatus.APPROVED.value
        ):
            # Return 404 rather than 403 to avoid leaking the existence of
            # non-approved tariffs to viewers.
            raise NotFoundError("Tariff", tariff_id)

        return self._to_response(tariff)

    # =========================================================================
    # Write operations
    # =========================================================================

    def create_tariff(self, data: TariffCreate, current_user: User) -> TariffResponse:
        """
        Create a new tariff in DRAFT status.

        Business Rule 1: Validates that the tariff period falls entirely
        within the parent contract's period. Performed at creation time.

        Business Rule 5: Overlap check is NOT performed here — only during
        the APPROVE workflow action.

        Args:
            data:         Validated TariffCreate payload.
            current_user: Must be CREATOR role (enforced by permission dependency).

        Raises:
            NotFoundError:      If the referenced contract does not exist.
            ContractPeriodError: If the tariff dates fall outside the contract.
        """
        contract = self._contract_repo.get_by_id(data.contract_id)
        if contract is None:
            raise NotFoundError("Contract", data.contract_id)

        # Business Rule 1
        self._assert_within_contract_period(
            tariff_from=data.valid_from,
            tariff_until=data.valid_until,
            contract=contract,
        )

        now = datetime.now(timezone.utc).replace(tzinfo=None)
        tariff = Tariff(
            id=str(uuid.uuid4()),
            contract_id=data.contract_id,
            container_size=data.container_size.value,
            move_type=data.move_type.value,
            currency=data.currency.value,
            price=data.price,
            valid_from=data.valid_from,
            valid_until=data.valid_until,
            status=TariffStatus.DRAFT.value,
            created_by=current_user.id,
            approved_by=None,
            rejected_reason=None,
            created_at=now,
            updated_at=now,
        )

        created = self._tariff_repo.add(tariff)
        # Re-fetch with relations for response building
        full = self._get_tariff_or_404(created.id)
        return self._to_response(full)

    def update_tariff(
        self,
        tariff_id: str,
        data: TariffUpdate,
        current_user: User,
    ) -> TariffResponse:
        """
        Update a tariff's mutable fields.

        Allowed status states for editing: DRAFT, REJECTED.
        Reason: PENDING tariffs are under review; APPROVED tariffs are locked.

        Business Rule 1: Re-validated after update if dates changed.
        Business Rule 5: Overlap NOT checked — only during approval.

        Args:
            tariff_id:    UUID of the tariff to update.
            data:         Partial update payload.
            current_user: Must be CREATOR role (enforced by dependency).

        Raises:
            NotFoundError:         If tariff not found.
            PermissionDeniedError: If tariff is not in an editable state.
            ContractPeriodError:   If updated dates violate the contract period.
        """
        tariff = self._get_tariff_or_404(tariff_id)
        self._assert_editable(tariff)

        # Apply partial updates
        if data.container_size is not None:
            tariff.container_size = data.container_size.value
        if data.move_type is not None:
            tariff.move_type = data.move_type.value
        if data.currency is not None:
            tariff.currency = data.currency.value
        if data.price is not None:
            tariff.price = data.price

        # Resolve the final date pair (existing values + any overrides)
        new_from = data.valid_from if data.valid_from is not None else tariff.valid_from
        new_until = data.valid_until if data.valid_until is not None else tariff.valid_until

        if data.valid_from is not None or data.valid_until is not None:
            # Validate cross-field date sanity after partial update
            if new_from >= new_until:
                raise BusinessRuleError("valid_from must be strictly before valid_until.")
            tariff.valid_from = new_from
            tariff.valid_until = new_until

        # Business Rule 1 — re-validate contract period after date change
        if data.valid_from is not None or data.valid_until is not None:
            contract = self._contract_repo.get_by_id(tariff.contract_id)
            if contract:
                self._assert_within_contract_period(
                    tariff_from=tariff.valid_from,
                    tariff_until=tariff.valid_until,
                    contract=contract,
                )

        tariff.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

        self._tariff_repo.refresh(tariff)
        full = self._get_tariff_or_404(tariff_id)
        return self._to_response(full)

    def delete_tariff(self, tariff_id: str, current_user: User) -> None:
        """
        Hard-delete a tariff.

        Only DRAFT tariffs may be deleted (workflow rule: DRAFT → DELETE).
        Any other status raises a domain exception.

        Args:
            tariff_id:    UUID of the tariff to delete.
            current_user: Must be CREATOR role (enforced by dependency).

        Raises:
            NotFoundError:         If tariff not found.
            InvalidTransitionError: If tariff is not in DRAFT status.
        """
        tariff = self._get_tariff_or_404(tariff_id)

        if tariff.status != TariffStatus.DRAFT.value:
            raise InvalidTransitionError(tariff.status, "DELETE")

        self._tariff_repo.delete(tariff)

    # =========================================================================
    # Workflow actions
    # =========================================================================

    def submit_tariff(self, tariff_id: str, current_user: User) -> TariffResponse:
        """
        Transition a tariff from DRAFT → PENDING.

        The tariff is now awaiting Approver review. The Creator can no longer
        edit it unless it is rejected.

        Args:
            tariff_id:    UUID of the tariff to submit.
            current_user: Must be CREATOR role (enforced by dependency).

        Raises:
            NotFoundError:         If tariff not found.
            InvalidTransitionError: If tariff is not in DRAFT status.
        """
        tariff = self._get_tariff_or_404(tariff_id)

        if tariff.status != TariffStatus.DRAFT.value:
            raise InvalidTransitionError(tariff.status, TariffStatus.PENDING.value)

        tariff.status = TariffStatus.PENDING.value
        tariff.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

        self._tariff_repo.refresh(tariff)
        full = self._get_tariff_or_404(tariff_id)
        return self._to_response(full)

    def approve_tariff(self, tariff_id: str, current_user: User) -> TariffResponse:
        """
        Transition a tariff from PENDING → APPROVED.

        Business Rules enforced:
          - Rule 2: Only APPROVED tariffs participate in overlap checks.
          - Rule 3: Overlap is scoped to same contract/size/moveType.
          - Rule 4: Boundary dates are inclusive.
          - Rule 5: Overlap check is performed HERE, at approval time.
          - Rule 7: Approver cannot approve their own tariff.

        Args:
            tariff_id:    UUID of the tariff to approve.
            current_user: Must be APPROVER role (enforced by dependency).

        Raises:
            NotFoundError:         If tariff not found.
            InvalidTransitionError: If tariff is not in PENDING status.
            SelfApprovalError:     If the approver is the same user who created it.
            TariffOverlapError:    If the tariff overlaps an already-APPROVED tariff.
        """
        tariff = self._get_tariff_or_404(tariff_id)

        # Workflow guard
        if tariff.status != TariffStatus.PENDING.value:
            raise InvalidTransitionError(tariff.status, TariffStatus.APPROVED.value)

        # Business Rule 7 — self-approval prevention
        if tariff.created_by == current_user.id:
            raise SelfApprovalError()

        # Business Rules 2–5 — overlap validation at approval time
        self._assert_no_approved_overlap(tariff)

        # Transition
        tariff.status = TariffStatus.APPROVED.value
        tariff.approved_by = current_user.id
        tariff.rejected_reason = None  # Clear any prior rejection reason
        tariff.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

        self._tariff_repo.refresh(tariff)
        full = self._get_tariff_or_404(tariff_id)
        return self._to_response(full)

    def reject_tariff(
        self,
        tariff_id: str,
        data: RejectRequest,
        current_user: User,
    ) -> TariffResponse:
        """
        Transition a tariff from PENDING → REJECTED.

        After rejection, the Creator may edit the tariff and resubmit it
        directly back to PENDING (via resubmit_tariff). There is no
        intermediate DRAFT state.

        Business Rule 7: Approver cannot reject their own tariff.

        Args:
            tariff_id:    UUID of the tariff to reject.
            data:         Rejection payload containing the required reason.
            current_user: Must be APPROVER role (enforced by dependency).

        Raises:
            NotFoundError:         If tariff not found.
            InvalidTransitionError: If tariff is not in PENDING status.
            SelfApprovalError:     If the approver created this tariff.
        """
        tariff = self._get_tariff_or_404(tariff_id)

        if tariff.status != TariffStatus.PENDING.value:
            raise InvalidTransitionError(tariff.status, TariffStatus.REJECTED.value)

        # Business Rule 7 — self-rejection also prevented for consistency
        if tariff.created_by == current_user.id:
            raise SelfApprovalError()

        tariff.status = TariffStatus.REJECTED.value
        tariff.approved_by = current_user.id
        tariff.rejected_reason = data.rejected_reason
        tariff.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

        self._tariff_repo.refresh(tariff)
        full = self._get_tariff_or_404(tariff_id)
        return self._to_response(full)

    def resubmit_tariff(self, tariff_id: str, current_user: User) -> TariffResponse:
        """
        Transition a tariff from REJECTED → PENDING (direct resubmission).

        The Creator resubmits a REJECTED tariff for re-review without going
        back through DRAFT. This matches the assignment requirement:
        "A rejected row can be edited and resubmitted."

        The rejection reason is cleared on resubmission.

        Args:
            tariff_id:    UUID of the tariff to resubmit.
            current_user: Must be CREATOR role (enforced by dependency).

        Raises:
            NotFoundError:         If tariff not found.
            InvalidTransitionError: If tariff is not in REJECTED status.
        """
        tariff = self._get_tariff_or_404(tariff_id)

        if tariff.status != TariffStatus.REJECTED.value:
            raise InvalidTransitionError(tariff.status, TariffStatus.PENDING.value)

        tariff.status = TariffStatus.PENDING.value
        tariff.rejected_reason = None
        tariff.approved_by = None  # Reset approver — fresh review cycle
        tariff.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

        self._tariff_repo.refresh(tariff)
        full = self._get_tariff_or_404(tariff_id)
        return self._to_response(full)

    # =========================================================================
    # Private business rule validators
    # =========================================================================

    def _assert_within_contract_period(
        self,
        tariff_from,
        tariff_until,
        contract,
    ) -> None:
        """
        Business Rule 1 — Contract period containment.

        The tariff's entire validity window must sit inside the contract's
        validity window. Both boundaries are checked.

        Example of violation:
            Contract: 01 Jan 2025 → 31 Dec 2025
            Tariff:   01 Nov 2025 → 28 Feb 2026  ← valid_until exceeds contract

        Raises:
            ContractPeriodError: On any date falling outside the contract period.
        """
        if tariff_from < contract.valid_from or tariff_until > contract.valid_until:
            raise ContractPeriodError()

    def _assert_editable(self, tariff: Tariff) -> None:
        """
        Enforce editable states: only DRAFT and REJECTED tariffs may be modified.

        Raises:
            PermissionDeniedError: If the tariff is in a non-editable state.
        """
        editable_statuses = {TariffStatus.DRAFT.value, TariffStatus.REJECTED.value}
        if tariff.status not in editable_statuses:
            raise PermissionDeniedError(
                f"Tariff in '{tariff.status}' status cannot be edited. "
                "Only DRAFT and REJECTED tariffs are editable."
            )

    def _assert_no_approved_overlap(self, tariff: Tariff) -> None:
        """
        Business Rules 2–5 — Overlap validation at approval time.

        Checks for any APPROVED tariff on the same contract with the same
        container size and move type that overlaps the candidate tariff's
        date range.

        The actual overlap SQL uses inclusive-boundary logic:
            existing.valid_from <= new.valid_until
            AND existing.valid_until >= new.valid_from

        This is implemented in TariffRepository.get_approved_overlapping.

        Raises:
            TariffOverlapError: If any overlapping APPROVED tariff is found.
        """
        conflicting = self._tariff_repo.get_approved_overlapping(
            contract_id=tariff.contract_id,
            container_size=tariff.container_size,
            move_type=tariff.move_type,
            valid_from=tariff.valid_from,
            valid_until=tariff.valid_until,
            exclude_tariff_id=tariff.id,  # Don't compare tariff against itself
        )

        if conflicting:
            raise TariffOverlapError()

    # =========================================================================
    # Private helpers
    # =========================================================================

    def _get_tariff_or_404(self, tariff_id: str) -> Tariff:
        """Load a tariff with all relations or raise NotFoundError."""
        tariff = self._tariff_repo.get_by_id_with_relations(tariff_id)
        if tariff is None:
            raise NotFoundError("Tariff", tariff_id)
        return tariff

    def _to_response(self, tariff: Tariff) -> TariffResponse:
        """
        Map a Tariff ORM instance (with loaded relations) to a TariffResponse.

        This is the canonical mapping function. It accesses relationship attributes
        that were eagerly loaded by the repository to avoid lazy-load N+1 queries.
        """
        return TariffResponse(
            id=tariff.id,
            contract_id=tariff.contract_id,
            container_size=tariff.container_size,
            move_type=tariff.move_type,
            currency=tariff.currency,
            price=tariff.price,
            valid_from=tariff.valid_from,
            valid_until=tariff.valid_until,
            status=tariff.status,
            rejected_reason=tariff.rejected_reason,
            created_by=tariff.created_by,
            approved_by=tariff.approved_by,
            creator_email=tariff.creator.email if tariff.creator else None,
            approver_email=tariff.approver.email if tariff.approver else None,
            contract_name=tariff.contract.name if tariff.contract else None,
            created_at=tariff.created_at,
            updated_at=tariff.updated_at,
        )
