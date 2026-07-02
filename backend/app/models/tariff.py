"""
Tariff ORM model.

The central entity of the system. A Tariff defines a price for a specific
container size and move type within a contract period. Tariffs progress
through the approval workflow: DRAFT → PENDING → APPROVED/REJECTED.

Key constraints enforced at the service layer (not DB-level):
  - Validity period must be within parent contract period (Rule 1)
  - No overlap with APPROVED tariffs of same contract/size/moveType (Rules 2–5)
  - Creator cannot approve own tariff (Rule 7)
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, UUIDMixin


class Tariff(UUIDMixin, TimestampMixin, Base):
    """
    Represents a freight tariff tied to a contract.

    Overlap detection key: (contract_id, container_size, move_type).
    Only APPROVED tariffs participate in overlap checks.

    Attributes:
        contract_id:      FK to the parent Contract.
        container_size:   Physical size of the shipping container.
        move_type:        Direction of cargo movement.
        currency:         Billing currency for the price.
        price:            Tariff rate as a fixed-point decimal.
        valid_from:       Start of the tariff's active period (inclusive).
        valid_until:      End of the tariff's active period (inclusive).
        status:           Current workflow state.
        created_by:       FK to the User who created this tariff.
        approved_by:      FK to the User who last approved/rejected this tariff.
        rejected_reason:  Human-readable rejection message from Approver.
    """

    __tablename__ = "tariffs"

    # ---------------------------------------------------------------------------
    # Contract relationship
    # ---------------------------------------------------------------------------

    contract_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("contracts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # ---------------------------------------------------------------------------
    # Categorical dimensions (stored as strings; validated at app layer)
    # ---------------------------------------------------------------------------

    container_size: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
    )
    move_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )
    currency: Mapped[str] = mapped_column(
        String(3),
        nullable=False,
    )

    # ---------------------------------------------------------------------------
    # Pricing
    # ---------------------------------------------------------------------------

    price: Mapped[Decimal] = mapped_column(
        # NUMERIC(12, 2): supports up to 9,999,999,999.99
        Numeric(precision=12, scale=2),
        nullable=False,
    )

    # ---------------------------------------------------------------------------
    # Validity period (dates are inclusive on both ends — Rule 4)
    # ---------------------------------------------------------------------------

    valid_from: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )
    valid_until: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    # ---------------------------------------------------------------------------
    # Workflow state
    # ---------------------------------------------------------------------------

    status: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        default="DRAFT",
        index=True,
    )
    rejected_reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        default=None,
    )

    # ---------------------------------------------------------------------------
    # User attribution
    # ---------------------------------------------------------------------------

    created_by: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    approved_by: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        default=None,
    )

    # ---------------------------------------------------------------------------
    # Relationships
    # ---------------------------------------------------------------------------

    contract: Mapped["Contract"] = relationship(  # noqa: F821
        "Contract",
        back_populates="tariffs",
        lazy="select",
    )
    creator: Mapped["User"] = relationship(  # noqa: F821
        "User",
        foreign_keys=[created_by],
        back_populates="created_tariffs",
        lazy="select",
    )
    approver: Mapped["User | None"] = relationship(  # noqa: F821
        "User",
        foreign_keys=[approved_by],
        back_populates="approved_tariffs",
        lazy="select",
    )

    def __repr__(self) -> str:
        return (
            f"<Tariff id={self.id!r} contract={self.contract_id!r} "
            f"size={self.container_size} move={self.move_type} "
            f"status={self.status!r}>"
        )
