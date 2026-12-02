from pydantic import BaseModel, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from backend.app.models import ProjectStatus, UserRole
from backend.app.schemas.user import UserOut, _normalize_and_validate_email

class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None
    category: Optional[str] = "Web Application"
    organization_id: Optional[int] = None

class ProjectCreate(ProjectBase):
    pass

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    status: Optional[ProjectStatus] = None

class ProjectMemberCreate(BaseModel):
    email: str
    role: UserRole = UserRole.DEVELOPER

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        return _normalize_and_validate_email(v)

class ProjectMemberOut(BaseModel):
    id: int
    user_id: int
    role: UserRole
    joined_at: datetime
    user: Optional[UserOut] = None

    class Config:
        from_attributes = True

class ProjectOut(ProjectBase):
    id: int
    status: ProjectStatus
    owner_id: int
    owner: Optional[UserOut] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ProjectDetailOut(ProjectOut):
    members: List[ProjectMemberOut] = []


class ProjectCommentCreate(BaseModel):
    section: str = "general"
    body: str

    @field_validator("body")
    @classmethod
    def validate_body(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Comment body cannot be empty")
        return cleaned


class ProjectCommentOut(BaseModel):
    id: int
    project_id: int
    author_id: int
    section: str
    body: str
    is_resolved: bool
    created_at: datetime
    author: Optional[UserOut] = None

    class Config:
        from_attributes = True


class SpecApprovalRequest(BaseModel):
    note: Optional[str] = None


class OrganizationCreate(BaseModel):
    name: str
    ai_token_budget: int = 0


class OrganizationOut(BaseModel):
    id: int
    name: str
    slug: str
    owner_id: int
    ai_token_budget: int
    created_at: datetime

    class Config:
        from_attributes = True


class AuditLogOut(BaseModel):
    id: int
    actor_user_id: Optional[int] = None
    actor_email: Optional[str] = None
    project_id: Optional[int] = None
    action: str
    resource_type: str
    resource_id: Optional[str] = None
    ip_address: Optional[str] = None
    request_id: Optional[str] = None
    details: Dict[str, Any] = {}
    created_at: datetime

    class Config:
        from_attributes = True


class GenerationJobOut(BaseModel):
    id: int
    project_id: int
    triggered_by: Optional[int] = None
    job_type: str
    status: str
    current_stage: Optional[str] = None
    progress_pct: int
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GitHubPushRequest(BaseModel):
    repo_full_name: str
    branch: str = "main"
    token: Optional[str] = None
    commit_message: str = "chore: scaffold generated monorepo via ProtoGen"


class JiraSyncRequest(BaseModel):
    base_url: str
    project_key: str
    email: Optional[str] = None
    api_token: Optional[str] = None
