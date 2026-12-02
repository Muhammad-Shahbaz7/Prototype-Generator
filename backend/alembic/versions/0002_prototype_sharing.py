"""Add prototype sharing token and enabled flag

Revision ID: 0002_prototype_sharing
Revises: 0001_initial_schema
Create Date: 2026-12-02 00:30:00.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0002_prototype_sharing"
down_revision: Union[str, None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("prototypes", sa.Column("share_token", sa.String(length=64), nullable=True))
    op.add_column("prototypes", sa.Column("share_enabled", sa.Boolean(), nullable=True, server_default=sa.false()))
    op.create_index("ix_prototypes_share_token", "prototypes", ["share_token"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_prototypes_share_token", table_name="prototypes")
    op.drop_column("prototypes", "share_enabled")
    op.drop_column("prototypes", "share_token")
