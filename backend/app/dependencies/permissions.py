"""
Role-based permission dependencies.

These are composable FastAPI dependencies that enforce role requirements
on individual endpoints. They depend on `get_current_user` and add a
role assertion on top of it.

Design pattern:
    Each permission factory returns a FastAPI dependency function.
    Depending on the endpoint's requirements, you can compose them:

    # Single role:
    current_user: User = Depends(require_role(UserRole.CREATOR))

    # Multiple allowed roles:
    current_user: User = Depends(require_any_role(UserRole.CREATOR, UserRole.APPROVER))

All permission violations raise PermissionDeniedError (→ 403 in main.py).
Frontend role-based UI hiding is cosmetic only — these server-side checks
are the authoritative gate.
"""

from __future__ import annotations

from collections.abc import Callable

from fastapi import Depends

from app.core.enums import UserRole
from app.core.exceptions import PermissionDeniedError
from app.dependencies.auth import get_current_user
from app.models.user import User


def require_role(*allowed_roles: UserRole) -> Callable[..., User]:
    """
    Return a FastAPI dependency that asserts the current user has one of
    the specified roles.

    Args:
        *allowed_roles: One or more UserRole values that are permitted.

    Returns:
        A dependency callable that yields the authenticated User if their
        role is in `allowed_roles`, or raises PermissionDeniedError.

    Usage:
        @router.post("/tariffs")
        def create(current_user: User = Depends(require_role(UserRole.CREATOR))):
            ...
    """
    role_names = {r.value for r in allowed_roles}
    readable = " or ".join(r.value for r in allowed_roles)

    def _dependency(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in role_names:
            raise PermissionDeniedError(
                f"This action requires the {readable} role. "
                f"Your role is {current_user.role}."
            )
        return current_user

    # Preserve the function name for FastAPI's dependency graph display
    _dependency.__name__ = f"require_{readable.lower().replace(' or ', '_or_')}"
    return _dependency


# ---------------------------------------------------------------------------
# Pre-built role dependencies — import and use directly in routers
# ---------------------------------------------------------------------------

#: Any authenticated user (all three roles are valid)
require_authenticated: Callable[..., User] = require_role(
    UserRole.CREATOR, UserRole.APPROVER, UserRole.VIEWER
)

#: Creator role only
require_creator: Callable[..., User] = require_role(UserRole.CREATOR)

#: Approver role only
require_approver: Callable[..., User] = require_role(UserRole.APPROVER)

#: Creator or Approver (Viewer excluded — read-only operations that Viewer cannot trigger)
require_creator_or_approver: Callable[..., User] = require_role(
    UserRole.CREATOR, UserRole.APPROVER
)
