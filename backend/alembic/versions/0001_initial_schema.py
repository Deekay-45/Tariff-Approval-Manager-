# ---------------------------------------------------------------------------
# Initial Schema Migration
#
# This migration is hand-authored to be explicit and readable, rather than
# relying purely on autogenerate. It creates all three core tables with the
# correct types, constraints, and indexes.
#
# To regenerate from autogenerate:
#   alembic revision --autogenerate -m "initial schema"
# ---------------------------------------------------------------------------

"""initial schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2025-01-01 00:00:00.000000 UTC

"""

from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # -----------------------------------------------------------------------
    # users
    # -----------------------------------------------------------------------
    op.create_table(
        "users",
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("role", sa.String(20), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="1"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=False),
            nullable=False,
            server_default=sa.text("(CURRENT_TIMESTAMP)"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=False),
            nullable=False,
            server_default=sa.text("(CURRENT_TIMESTAMP)"),
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_users_id", "users", ["id"], unique=False)
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    # -----------------------------------------------------------------------
    # contracts
    # -----------------------------------------------------------------------
    op.create_table(
        "contracts",
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("valid_from", sa.Date(), nullable=False),
        sa.Column("valid_until", sa.Date(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=False),
            nullable=False,
            server_default=sa.text("(CURRENT_TIMESTAMP)"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=False),
            nullable=False,
            server_default=sa.text("(CURRENT_TIMESTAMP)"),
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_contracts_id", "contracts", ["id"], unique=False)

    # -----------------------------------------------------------------------
    # tariffs
    # -----------------------------------------------------------------------
    op.create_table(
        "tariffs",
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("contract_id", sa.String(36), nullable=False),
        sa.Column("container_size", sa.String(10), nullable=False),
        sa.Column("move_type", sa.String(20), nullable=False),
        sa.Column("currency", sa.String(3), nullable=False),
        sa.Column("price", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("valid_from", sa.Date(), nullable=False),
        sa.Column("valid_until", sa.Date(), nullable=False),
        sa.Column("status", sa.String(10), nullable=False, server_default="DRAFT"),
        sa.Column("rejected_reason", sa.Text(), nullable=True),
        sa.Column("created_by", sa.String(36), nullable=False),
        sa.Column("approved_by", sa.String(36), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=False),
            nullable=False,
            server_default=sa.text("(CURRENT_TIMESTAMP)"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=False),
            nullable=False,
            server_default=sa.text("(CURRENT_TIMESTAMP)"),
        ),
        sa.ForeignKeyConstraint(
            ["contract_id"],
            ["contracts.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["created_by"],
            ["users.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["approved_by"],
            ["users.id"],
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_tariffs_id", "tariffs", ["id"], unique=False)
    op.create_index("ix_tariffs_contract_id", "tariffs", ["contract_id"], unique=False)
    op.create_index("ix_tariffs_status", "tariffs", ["status"], unique=False)
    op.create_index("ix_tariffs_created_by", "tariffs", ["created_by"], unique=False)

    # Composite index for the overlap query (contract_id, container_size, move_type, status)
    # This is the hot path for approval validation and must be indexed.
    op.create_index(
        "ix_tariffs_overlap_check",
        "tariffs",
        ["contract_id", "container_size", "move_type", "status"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_tariffs_overlap_check", table_name="tariffs")
    op.drop_index("ix_tariffs_created_by", table_name="tariffs")
    op.drop_index("ix_tariffs_status", table_name="tariffs")
    op.drop_index("ix_tariffs_contract_id", table_name="tariffs")
    op.drop_index("ix_tariffs_id", table_name="tariffs")
    op.drop_table("tariffs")

    op.drop_index("ix_contracts_id", table_name="contracts")
    op.drop_table("contracts")

    op.drop_index("ix_users_email", table_name="users")
    op.drop_index("ix_users_id", table_name="users")
    op.drop_table("users")
