"""
Domain enumerations for the Tariff Approval Manager.

These enums are the single source of truth for all categorical values.
They are used by SQLAlchemy models (via native Python Enum storage),
Pydantic schemas (for request/response validation), and service logic.
"""

import enum


class UserRole(str, enum.Enum):
    """Defines the three roles that govern all access control decisions."""

    CREATOR = "CREATOR"
    APPROVER = "APPROVER"
    VIEWER = "VIEWER"


class ContainerSize(str, enum.Enum):
    """ISO standard shipping container sizes supported by the system."""

    TWENTY_FT = "20FT"
    FORTY_FT = "40FT"
    FORTY_FIVE_FT = "45FT"


class MoveType(str, enum.Enum):
    """Describes the direction or nature of the cargo movement."""

    IMPORT = "IMPORT"
    EXPORT = "EXPORT"
    TRANSSHIPMENT = "TRANSSHIPMENT"


class Currency(str, enum.Enum):
    """Supported billing currencies for tariff pricing."""

    USD = "USD"
    EUR = "EUR"


class TariffStatus(str, enum.Enum):
    """
    Workflow states for a tariff record.

    Valid transitions:
        DRAFT      → PENDING    (Creator submits)
        PENDING    → APPROVED   (Approver approves)
        PENDING    → REJECTED   (Approver rejects)
        REJECTED   → PENDING    (Creator resubmits)
    """

    DRAFT = "DRAFT"
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
