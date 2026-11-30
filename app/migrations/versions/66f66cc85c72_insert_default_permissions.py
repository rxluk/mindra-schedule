
"""Insert default permissions."""

from datetime import datetime, timezone
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


# Revision identifiers, used by Alembic.
revision: str = "66f66cc85c72"
down_revision: Union[str, Sequence[str], None] = "fdaeab09038f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


PERMISSIONS_NAMES = [
    # Users
    "user:create",
    "user:read",
    "user:update",
    "user:delete",

    # Clients
    "person:create",
    "person:read",
    "person:update",
    "person:delete",

    # Appointments
    "appointment:create",
    "appointment:read",
    "appointment:update",
    "appointment:cancel",
    "appointment:complete",
    "appointment:no_show",

    # Services
    "service:create",
    "service:read",
    "service:update",
    "service:delete",

    # Availability (Slots + AvailableDays)
    "availability:create",
    "availability:read",
    "availability:update",
    "availability:delete",

    # Roles
    "role:create",
    "role:read",
    "role:update",
    "role:delete",
    "role:permissions:manage",
]


def upgrade() -> None:
    """Insert default permissions."""

    now = datetime.now(timezone.utc)

    permissions = sa.table(
        "permissions",
        sa.column("name", sa.String),
        sa.column("created_at", sa.DateTime(timezone=True)),
        sa.column("updated_at", sa.DateTime(timezone=True)),
    )

    permissions_data = [
        {
            "name": name,
            "created_at": now,
            "updated_at": now,
        }
        for name in PERMISSIONS_NAMES
    ]

    op.bulk_insert(permissions, permissions_data)


def downgrade() -> None:
    """Remove default permissions."""

    permissions = sa.table(
        "permissions",
        sa.column("name", sa.String),
    )

    statement = sa.delete(permissions).where(
        permissions.c.name.in_(PERMISSIONS_NAMES)
    )

    op.execute(statement)
