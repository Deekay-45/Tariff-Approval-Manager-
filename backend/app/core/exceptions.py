"""
Custom domain exception hierarchy for the Tariff Approval Manager.

Design principle: Services raise domain exceptions; route handlers catch them
and map to appropriate HTTP responses. This keeps business logic completely
decoupled from the HTTP transport layer.

Exception hierarchy:
    AppError (base)
    ├── NotFoundError          → 404
    ├── ConflictError          → 409
    ├── ValidationError        → 400
    │   ├── ContractPeriodError
    │   ├── TariffOverlapError
    │   └── InvalidTransitionError
    ├── PermissionDeniedError  → 403
    └── AuthenticationError    → 401
"""

from __future__ import annotations


class AppError(Exception):
    """Base exception for all application-level errors."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


# ---------------------------------------------------------------------------
# 404 Not Found
# ---------------------------------------------------------------------------


class NotFoundError(AppError):
    """Raised when a requested resource does not exist."""

    def __init__(self, resource: str, identifier: str | None = None) -> None:
        detail = f"{resource} not found"
        if identifier:
            detail = f"{resource} '{identifier}' not found"
        super().__init__(detail)


# ---------------------------------------------------------------------------
# 409 Conflict
# ---------------------------------------------------------------------------


class ConflictError(AppError):
    """Raised when an operation would violate a uniqueness constraint."""

    pass


# ---------------------------------------------------------------------------
# 400 Validation / Business Rule Violations
# ---------------------------------------------------------------------------


class BusinessRuleError(AppError):
    """
    Base for all business rule violations.
    Maps to HTTP 400 Bad Request.
    """

    pass


class ContractPeriodError(BusinessRuleError):
    """
    Raised when a tariff's validity period falls outside its parent
    contract's validity period (Business Rule 1).
    """

    def __init__(self) -> None:
        super().__init__(
            "Tariff dates must fall inside the contract validity period."
        )


class TariffOverlapError(BusinessRuleError):
    """
    Raised when approving a tariff that overlaps with an already APPROVED
    tariff for the same contract, container size, and move type
    (Business Rules 2–5).
    """

    def __init__(self) -> None:
        super().__init__(
            "This tariff overlaps with an already approved tariff "
            "for the same contract, container size, and move type."
        )


class InvalidTransitionError(BusinessRuleError):
    """
    Raised when a requested workflow transition is not permitted from the
    tariff's current status.
    """

    def __init__(self, current: str, requested: str) -> None:
        super().__init__(
            f"Cannot transition tariff from '{current}' to '{requested}'."
        )


# ---------------------------------------------------------------------------
# 403 Forbidden
# ---------------------------------------------------------------------------


class PermissionDeniedError(AppError):
    """
    Raised when the authenticated user's role does not permit the
    requested operation.
    """

    def __init__(self, message: str = "You do not have permission to perform this action.") -> None:
        super().__init__(message)


class SelfApprovalError(PermissionDeniedError):
    """
    Raised specifically when an approver attempts to approve a tariff
    they themselves created (Business Rule 7).
    """

    def __init__(self) -> None:
        super().__init__("You cannot approve your own tariff.")


# ---------------------------------------------------------------------------
# 401 Unauthenticated
# ---------------------------------------------------------------------------


class AuthenticationError(AppError):
    """Raised when authentication credentials are missing or invalid."""

    def __init__(self, message: str = "Authentication credentials are invalid or expired.") -> None:
        super().__init__(message)
