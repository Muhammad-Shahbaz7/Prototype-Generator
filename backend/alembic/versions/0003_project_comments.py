"""Add project review comments table

Revision ID: 0003_project_comments
Revises: 0002_prototype_sharing
Create Date: 2026-12-02 01:00:00.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0003_project_comments"
down_revision: Union[str, None] = "0002_prototype_sharing"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "project_comments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("author_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("section", sa.String(length=50), nullable=False, server_default="general"),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("is_resolved", sa.Boolean(), nullable=True, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_project_comments_id", "project_comments", ["id"])
    op.create_index("ix_project_comments_project_id", "project_comments", ["project_id"])


def downgrade() -> None:
    op.drop_index("ix_project_comments_project_id", table_name="project_comments")
    op.drop_index("ix_project_comments_id", table_name="project_comments")
    op.drop_table("project_comments")
