from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from backend.app.models import ProjectStatus, UserRole
from backend.app.schemas.user import UserOut

class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None
    category: Optional[str] = "Web Application"

class ProjectCreate(ProjectBase):
    pass

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    status: Optional[ProjectStatus] = None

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
