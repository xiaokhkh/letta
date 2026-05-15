"""add delete_protected to agents

Revision ID: 7bb19f21a9e4
Revises: 1c28e167b74f
Create Date: 2026-05-15 21:50:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "7bb19f21a9e4"
down_revision: Union[str, None] = "1c28e167b74f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    agent_columns = {column["name"] for column in inspector.get_columns("agents")}
    if "delete_protected" not in agent_columns:
        op.add_column("agents", sa.Column("delete_protected", sa.Boolean(), server_default=sa.false(), nullable=False))


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    agent_columns = {column["name"] for column in inspector.get_columns("agents")}
    if "delete_protected" in agent_columns:
        op.drop_column("agents", "delete_protected")
