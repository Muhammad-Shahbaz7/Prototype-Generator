"""Initial schema for AI Requirements-to-Prototype Generator

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-02 00:00:00.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    user_role_enum = sa.Enum("admin", "project_manager", "developer", name="userrole")
    project_status_enum = sa.Enum(
        "draft", "analyzing", "spec_approved", "prototype_ready", "completed", name="projectstatus"
    )

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=True),
        sa.Column("role", user_role_enum, nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_users_id", "users", ["id"])
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "projects",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("category", sa.String(length=100), nullable=True),
        sa.Column("status", project_status_enum, nullable=True),
        sa.Column("owner_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_projects_id", "projects", ["id"])
    op.create_index("ix_projects_name", "projects", ["name"])

    op.create_table(
        "project_members",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("role", user_role_enum, nullable=True),
        sa.Column("joined_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_project_members_id", "project_members", ["id"])

    op.create_table(
        "requirements",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id"), nullable=False, unique=True),
        sa.Column("raw_input", sa.Text(), nullable=True),
        sa.Column("problem_statement", sa.Text(), nullable=True),
        sa.Column("target_audience", sa.Text(), nullable=True),
        sa.Column("project_purpose", sa.Text(), nullable=True),
        sa.Column("business_objectives", sa.JSON(), nullable=True),
        sa.Column("user_roles_identified", sa.JSON(), nullable=True),
        sa.Column("functional_requirements", sa.JSON(), nullable=True),
        sa.Column("non_functional_requirements", sa.JSON(), nullable=True),
        sa.Column("business_rules", sa.JSON(), nullable=True),
        sa.Column("system_constraints", sa.JSON(), nullable=True),
        sa.Column("clarification_questions", sa.JSON(), nullable=True),
        sa.Column("implementation_guide", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_requirements_id", "requirements", ["id"])

    op.create_table(
        "software_modules",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("key_features", sa.JSON(), nullable=True),
        sa.Column("inputs", sa.JSON(), nullable=True),
        sa.Column("outputs", sa.JSON(), nullable=True),
        sa.Column("permissions", sa.JSON(), nullable=True),
        sa.Column("dependencies", sa.JSON(), nullable=True),
        sa.Column("order_index", sa.Integer(), nullable=True),
    )
    op.create_index("ix_software_modules_id", "software_modules", ["id"])

    op.create_table(
        "user_stories",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("module_name", sa.String(length=255), nullable=True),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("user_role", sa.String(length=100), nullable=False),
        sa.Column("action", sa.Text(), nullable=False),
        sa.Column("benefit", sa.Text(), nullable=False),
        sa.Column("acceptance_criteria", sa.JSON(), nullable=True),
        sa.Column("priority", sa.String(length=20), nullable=True),
        sa.Column("status", sa.String(length=50), nullable=True),
    )
    op.create_index("ix_user_stories_id", "user_stories", ["id"])

    op.create_table(
        "database_schemas",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id"), nullable=False, unique=True),
        sa.Column("schema_name", sa.String(length=100), nullable=True),
        sa.Column("tables_spec", sa.JSON(), nullable=True),
        sa.Column("mermaid_erd", sa.Text(), nullable=True),
        sa.Column("sql_ddl", sa.Text(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_database_schemas_id", "database_schemas", ["id"])

    op.create_table(
        "prototypes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id"), nullable=False, unique=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("current_version", sa.Integer(), nullable=True),
        sa.Column("screens_spec", sa.JSON(), nullable=True),
        sa.Column("theme_config", sa.JSON(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_prototypes_id", "prototypes", ["id"])

    op.create_table(
        "prototype_versions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("prototype_id", sa.Integer(), sa.ForeignKey("prototypes.id"), nullable=False),
        sa.Column("version_number", sa.Integer(), nullable=False),
        sa.Column("change_summary", sa.Text(), nullable=True),
        sa.Column("screens_snapshot", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_prototype_versions_id", "prototype_versions", ["id"])

    op.create_table(
        "ai_interaction_history",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("instruction", sa.Text(), nullable=False),
        sa.Column("prompt_type", sa.String(length=100), nullable=False),
        sa.Column("model_used", sa.String(length=100), nullable=True),
        sa.Column("response_payload", sa.JSON(), nullable=True),
        sa.Column("status", sa.String(length=50), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_ai_interaction_history_id", "ai_interaction_history", ["id"])


def downgrade() -> None:
    op.drop_index("ix_ai_interaction_history_id", table_name="ai_interaction_history")
    op.drop_table("ai_interaction_history")
    op.drop_index("ix_prototype_versions_id", table_name="prototype_versions")
    op.drop_table("prototype_versions")
    op.drop_index("ix_prototypes_id", table_name="prototypes")
    op.drop_table("prototypes")
    op.drop_index("ix_database_schemas_id", table_name="database_schemas")
    op.drop_table("database_schemas")
    op.drop_index("ix_user_stories_id", table_name="user_stories")
    op.drop_table("user_stories")
    op.drop_index("ix_software_modules_id", table_name="software_modules")
    op.drop_table("software_modules")
    op.drop_index("ix_requirements_id", table_name="requirements")
    op.drop_table("requirements")
    op.drop_index("ix_project_members_id", table_name="project_members")
    op.drop_table("project_members")
    op.drop_index("ix_projects_name", table_name="projects")
    op.drop_index("ix_projects_id", table_name="projects")
    op.drop_table("projects")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_index("ix_users_id", table_name="users")
    op.drop_table("users")
