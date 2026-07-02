"""
Models package — re-exports all ORM models.

This module must be imported by Alembic's env.py (via `from app.models import *`
or `from app import models`) so that all table metadata is registered on
`Base.metadata` before migrations are generated or applied.
"""

from app.models.contract import Contract
from app.models.tariff import Tariff
from app.models.user import User

__all__ = ["User", "Contract", "Tariff"]
