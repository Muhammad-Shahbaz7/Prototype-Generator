from typing import List, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models import Project, ProjectMember, User, UserRole, ProjectStatus
from backend.app.schemas.project import ProjectCreate, ProjectUpdate, ProjectOut, ProjectDetailOut
from backend.app.api.deps import get_current_user, get_project_for_user

router = APIRouter()

@router.post("/", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(
    project_in: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Create a new software project (FR-02 & SRS Section 3).
    Project Managers and Admins can create projects; Developers have technical review access.
    """
    if current_user.role == UserRole.DEVELOPER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Developer accounts have technical review access (SRS Section 3). Project creation is reserved for Project Managers and Administrators."
        )

    project = Project(
        name=project_in.name,
        description=project_in.description,
        category=project_in.category or "Web Application",
        status=ProjectStatus.DRAFT,
        owner_id=current_user.id
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project

@router.get("/", response_model=List[ProjectOut])
def list_projects(
    scope: Optional[str] = Query("mine", description="Filter scope: 'mine' for own projects, 'all' for admin global view"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    List projects for the current user.
    - Default (scope='mine'): STRICT isolation - returns ONLY projects owned by current user or where they are a member.
    - Admin with scope='all': Returns all system projects across the organization (SRS Section 3).
    """
    if current_user.role == UserRole.ADMIN and scope == "all":
        return db.query(Project).order_by(Project.created_at.desc()).all()

    # User's owned projects + projects where user is explicitly an assigned member
    member_projects = db.query(ProjectMember.project_id).filter(ProjectMember.user_id == current_user.id).all()
    member_ids = [m[0] for m in member_projects]

    if member_ids:
        projects = db.query(Project).filter(
            (Project.owner_id == current_user.id) | (Project.id.in_(member_ids))
        ).order_by(Project.created_at.desc()).all()
    else:
        projects = db.query(Project).filter(
            Project.owner_id == current_user.id
        ).order_by(Project.created_at.desc()).all()

    return projects

@router.get("/{project_id}", response_model=ProjectDetailOut)
def get_project(
    project_id: int,
    project: Project = Depends(get_project_for_user),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Get project details by ID.
    """
    return project

@router.put("/{project_id}", response_model=ProjectOut)
def update_project(
    project_id: int,
    project_update: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    """
    Update project details.
    """
    if current_user.role != UserRole.ADMIN and project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to modify this project")

    if project_update.name is not None:
        project.name = project_update.name
    if project_update.description is not None:
        project.description = project_update.description
    if project_update.category is not None:
        project.category = project_update.category
    if project_update.status is not None:
        project.status = project_update.status

    db.add(project)
    db.commit()
    db.refresh(project)
    return project

@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> None:
    """
    Delete a project.
    """
    if current_user.role != UserRole.ADMIN and project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only project owner or admin can delete this project")

    db.delete(project)
    db.commit()
    return None
