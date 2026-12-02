import enum
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from backend.app.core.database import Base


def _utc_now():
    return datetime.now(timezone.utc)

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    PROJECT_MANAGER = "project_manager"
    DEVELOPER = "developer"

class ProjectStatus(str, enum.Enum):
    DRAFT = "draft"
    ANALYZING = "analyzing"
    SPEC_APPROVED = "spec_approved"
    PROTOTYPE_READY = "prototype_ready"
    COMPLETED = "completed"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    role = Column(Enum(UserRole), default=UserRole.PROJECT_MANAGER, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=_utc_now)
    updated_at = Column(DateTime, default=_utc_now, onupdate=_utc_now)

    # Relationships
    projects = relationship("Project", back_populates="owner", cascade="all, delete-orphan")
    memberships = relationship("ProjectMember", back_populates="user", cascade="all, delete-orphan")


class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True, index=True, nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    ai_token_budget = Column(Integer, default=0)
    created_at = Column(DateTime, default=_utc_now)

    owner = relationship("User")
    projects = relationship("Project", back_populates="organization")


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    category = Column(String(100), default="Web Application")
    status = Column(Enum(ProjectStatus), default=ProjectStatus.DRAFT)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True, index=True)
    created_at = Column(DateTime, default=_utc_now)
    updated_at = Column(DateTime, default=_utc_now, onupdate=_utc_now)

    # Relationships
    owner = relationship("User", back_populates="projects")
    organization = relationship("Organization", back_populates="projects")
    members = relationship("ProjectMember", back_populates="project", cascade="all, delete-orphan")
    requirement_record = relationship("Requirement", back_populates="project", uselist=False, cascade="all, delete-orphan")
    modules = relationship("SoftwareModule", back_populates="project", cascade="all, delete-orphan")
    user_stories = relationship("UserStory", back_populates="project", cascade="all, delete-orphan")
    database_schema = relationship("DatabaseSchema", back_populates="project", uselist=False, cascade="all, delete-orphan")
    prototype = relationship("Prototype", back_populates="project", uselist=False, cascade="all, delete-orphan")
    ai_histories = relationship("AIInteractionHistory", back_populates="project", cascade="all, delete-orphan")
    comments = relationship("ProjectComment", back_populates="project", cascade="all, delete-orphan")
    generation_jobs = relationship("GenerationJob", back_populates="project", cascade="all, delete-orphan")

class ProjectMember(Base):
    __tablename__ = "project_members"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.DEVELOPER)
    joined_at = Column(DateTime, default=_utc_now)

    project = relationship("Project", back_populates="members")
    user = relationship("User", back_populates="memberships")

class Requirement(Base):
    __tablename__ = "requirements"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), unique=True, nullable=False)
    raw_input = Column(Text, nullable=True)
    problem_statement = Column(Text, nullable=True)
    target_audience = Column(Text, nullable=True)
    project_purpose = Column(Text, nullable=True)
    business_objectives = Column(JSON, default=list)
    user_roles_identified = Column(JSON, default=list)
    functional_requirements = Column(JSON, default=list)
    non_functional_requirements = Column(JSON, default=list)
    business_rules = Column(JSON, default=list)
    system_constraints = Column(JSON, default=list)
    clarification_questions = Column(JSON, default=list)
    implementation_guide = Column(JSON, default=dict)
    created_at = Column(DateTime, default=_utc_now)
    updated_at = Column(DateTime, default=_utc_now, onupdate=_utc_now)

    project = relationship("Project", back_populates="requirement_record")

class SoftwareModule(Base):
    __tablename__ = "software_modules"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    key_features = Column(JSON, default=list)
    inputs = Column(JSON, default=list)
    outputs = Column(JSON, default=list)
    permissions = Column(JSON, default=list)
    dependencies = Column(JSON, default=list)
    order_index = Column(Integer, default=0)

    project = relationship("Project", back_populates="modules")

class UserStory(Base):
    __tablename__ = "user_stories"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    module_name = Column(String(255), nullable=True)
    title = Column(String(255), nullable=False)
    user_role = Column(String(100), nullable=False)
    action = Column(Text, nullable=False)
    benefit = Column(Text, nullable=False)
    acceptance_criteria = Column(JSON, default=list)
    priority = Column(String(20), default="Medium")  # High, Medium, Low
    status = Column(String(50), default="Pending")

    project = relationship("Project", back_populates="user_stories")

class DatabaseSchema(Base):
    __tablename__ = "database_schemas"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), unique=True, nullable=False)
    schema_name = Column(String(100), default="public")
    tables_spec = Column(JSON, default=list)  # Table definitions, columns, data types, keys
    mermaid_erd = Column(Text, nullable=True)
    sql_ddl = Column(Text, nullable=True)
    updated_at = Column(DateTime, default=_utc_now, onupdate=_utc_now)

    project = relationship("Project", back_populates="database_schema")

class Prototype(Base):
    __tablename__ = "prototypes"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    current_version = Column(Integer, default=1)
    screens_spec = Column(JSON, default=list)  # Array of screen definitions, layouts, controls, sample data
    theme_config = Column(JSON, default=dict)
    share_token = Column(String(64), unique=True, index=True, nullable=True)
    share_enabled = Column(Boolean, default=False)
    updated_at = Column(DateTime, default=_utc_now, onupdate=_utc_now)

    project = relationship("Project", back_populates="prototype")
    versions = relationship("PrototypeVersion", back_populates="prototype", cascade="all, delete-orphan")

class PrototypeVersion(Base):
    __tablename__ = "prototype_versions"

    id = Column(Integer, primary_key=True, index=True)
    prototype_id = Column(Integer, ForeignKey("prototypes.id"), nullable=False)
    version_number = Column(Integer, nullable=False)
    change_summary = Column(Text, nullable=True)
    screens_snapshot = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=_utc_now)

    prototype = relationship("Prototype", back_populates="versions")

class AIInteractionHistory(Base):
    __tablename__ = "ai_interaction_history"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    instruction = Column(Text, nullable=False)
    prompt_type = Column(String(100), nullable=False)
    model_used = Column(String(100), nullable=True)
    response_payload = Column(JSON, nullable=True)
    status = Column(String(50), default="success")
    created_at = Column(DateTime, default=_utc_now)

    project = relationship("Project", back_populates="ai_histories")


class ProjectComment(Base):
    __tablename__ = "project_comments"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    section = Column(String(50), default="general", nullable=False)
    body = Column(Text, nullable=False)
    is_resolved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=_utc_now)

    project = relationship("Project", back_populates="comments")
    author = relationship("User")


class RevokedToken(Base):
    __tablename__ = "revoked_tokens"

    id = Column(Integer, primary_key=True, index=True)
    jti = Column(String(64), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    expires_at = Column(DateTime, nullable=False)
    revoked_at = Column(DateTime, default=_utc_now)

    user = relationship("User")


class AuditLog(Base):
    """Immutable compliance audit trail across auth, governance, and project actions."""

    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    actor_user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    actor_email = Column(String(255), nullable=True)
    project_id = Column(Integer, nullable=True, index=True)
    action = Column(String(100), nullable=False, index=True)
    resource_type = Column(String(50), nullable=False, index=True)
    resource_id = Column(String(64), nullable=True)
    ip_address = Column(String(64), nullable=True)
    request_id = Column(String(64), nullable=True, index=True)
    details = Column(JSON, default=dict)
    created_at = Column(DateTime, default=_utc_now, index=True)

    actor = relationship("User")


class GenerationJob(Base):
    """Persistent execution record for AI generation pipelines and background tasks."""

    __tablename__ = "generation_jobs"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    triggered_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    job_type = Column(String(50), default="full_pipeline", nullable=False)
    status = Column(String(30), default="pending", nullable=False, index=True)
    current_stage = Column(String(50), nullable=True)
    progress_pct = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=_utc_now)
    updated_at = Column(DateTime, default=_utc_now, onupdate=_utc_now)

    project = relationship("Project", back_populates="generation_jobs")
