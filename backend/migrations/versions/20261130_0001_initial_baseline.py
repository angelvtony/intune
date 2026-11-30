"""Initial Alembic baseline revision.

Revision ID: 20261130_0001
Revises:
Create Date: 2026-11-30 00:00:00.000000

"""
from collections.abc import Sequence


# revision identifiers, used by Alembic.
revision: str = "20261130_0001"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Establish baseline Alembic version tracking without domain tables."""
    pass


def downgrade() -> None:
    """Revert baseline revision."""
    pass
