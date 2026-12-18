"""Password hashing and role-based access control (RBAC)."""
from typing import Any, Optional, Set

import bcrypt

from database.models import User

# Permission matrix per role
ROLE_PERMISSIONS: dict[str, Set[str]] = {
    "Admin": {
        "view", "edit", "upload", "run_automation",
        "manage_risks", "manage_users", "export",
    },
    "Assessor": {
        "view", "edit", "upload", "run_automation",
        "manage_risks", "export",
    },
    "Auditor": {"view", "export"},
}


def hash_password(password: str) -> str:
    """Return a bcrypt hash for the given plaintext password."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Constant-time-ish verification of a password against its bcrypt hash."""
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def authenticate(session: Any, username: str, password: str) -> Optional[User]:
    """Return the User on successful authentication, else None."""
    user = session.query(User).filter(User.username == username).first()
    if user and verify_password(password, user.password_hash):
        return user
    return None


def has_permission(role: str, permission: str) -> bool:
    """Check whether a role is granted a permission."""
    return permission in ROLE_PERMISSIONS.get(role, set())
