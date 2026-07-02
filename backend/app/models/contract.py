"""
Contract ORM model.

A Contract defines the commercial agreement period within which tariffs
operate. All tariff validity periods must fall entirely within their parent
contract's validity period (Business Rule 1).
"""

from __future__ import annotations

from datetime import date

from sqlalchemy import Date, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, UUIDMixin


class Contract(UUIDMixin, TimestampMixin, Base):
    """
    Represents a commercial shipping contract.

    A contract acts as a container for tariff records. The validity window
    (valid_from → valid_until) constrains all child tariffs.

    Relationships:
        - tariffs: all Tariff records belonging to this contract
    """

    __tablename__ = "contracts"

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    valid_from: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )
    valid_until: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    # ---------------------------------------------------------------------------
    # Relationships
    # ---------------------------------------------------------------------------

    tariffs: Mapped[list["Tariff"]] = relationship(  # noqa: F821
        "Tariff",
        back_populates="contract",
        cascade="all, delete-orphan",  # Hard delete cascades to child tariffs
        lazy="select",
    )

    def __repr__(self) -> str:
        return (
            f"<Contract id={self.id!r} name={self.name!r} "
            f"valid={self.valid_from}→{self.valid_until}>"
        )
