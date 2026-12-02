from typing import List, Any, Optional, Annotated
from fastapi import APIRouter, Depends, HTTPException, Request, status, Query
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models import (
    AIInteractionHistory,
    AuditLog,
    DatabaseSchema,
    Organization,
    Project,
    ProjectComment,
    ProjectMember,
    ProjectStatus,
    Prototype,
    SoftwareModule,
    User,
    UserRole,
    UserStory,
)
from backend.app.schemas.project import (
    GitHubPushRequest,
    JiraSyncRequest,
    ProjectCreate,
    ProjectUpdate,
    ProjectOut,
    ProjectDetailOut,
    ProjectMemberCreate,
    ProjectMemberOut,
    ProjectCommentCreate,
    ProjectCommentOut,
    SpecApprovalRequest,
)
from backend.app.services.audit import record_audit_event
from backend.app.services.integrations import prepare_github_commit_files, sync_stories_to_jira
from backend.app.services.mailer import email_service
from backend.app.api.deps import get_current_user, get_project_for_user

router = APIRouter()

@router.post("/", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(
    project_in: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    request: Request = None,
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

    org_id = getattr(project_in, "organization_id", None)
    if org_id is not None:
        org = db.query(Organization).filter(Organization.id == org_id).first()
        if not org or (current_user.role != UserRole.ADMIN and org.owner_id != current_user.id):
            raise HTTPException(status_code=403, detail="Not authorized to create project under this organization")

    project = Project(
        name=project_in.name,
        description=project_in.description,
        category=project_in.category or "Web Application",
        status=ProjectStatus.DRAFT,
        owner_id=current_user.id,
        organization_id=org_id,
    )
    db.add(project)
    db.flush()
    record_audit_event(
        db,
        action="project.created",
        resource_type="project",
        actor=current_user,
        project_id=project.id,
        resource_id=project.id,
        request=request,
        details={"name": project.name, "organization_id": org_id},
    )
    db.commit()
    db.refresh(project)
    return project

@router.get("/", response_model=List[ProjectOut])
def list_projects(
    scope: Annotated[Optional[str], Query(description="Filter scope: 'mine' for own projects, 'all' for admin global view")] = "mine",
    search: Annotated[Optional[str], Query(description="Optional case-insensitive project name/description search")] = None,
    status_filter: Annotated[Optional[ProjectStatus], Query(description="Optional lifecycle status filter")] = None,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    List projects for the current user with optional search, status filter, and pagination.
    """
    query = db.query(Project)

    if not (current_user.role == UserRole.ADMIN and scope == "all"):
        member_projects = db.query(ProjectMember.project_id).filter(ProjectMember.user_id == current_user.id).all()
        member_ids = [m[0] for m in member_projects]
        if member_ids:
            query = query.filter((Project.owner_id == current_user.id) | (Project.id.in_(member_ids)))
        else:
            query = query.filter(Project.owner_id == current_user.id)

    if search and search.strip():
        pattern = f"%{search.strip()}%"
        query = query.filter((Project.name.ilike(pattern)) | (Project.description.ilike(pattern)))

    if status_filter is not None:
        query = query.filter(Project.status == status_filter)

    return query.order_by(Project.created_at.desc()).offset(skip).limit(limit).all()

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
    project: Project = Depends(get_project_for_user),
    request: Request = None,
) -> None:
    """
    Delete a project.
    """
    if current_user.role != UserRole.ADMIN and project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only project owner or admin can delete this project")

    record_audit_event(
        db,
        action="project.deleted",
        resource_type="project",
        actor=current_user,
        project_id=project.id,
        resource_id=project.id,
        request=request,
        details={"name": project.name},
    )
    db.delete(project)
    db.commit()
    return None


@router.get("/{project_id}/members", response_model=List[ProjectMemberOut])
def list_project_members(
    project_id: int,
    db: Session = Depends(get_db),
    project: Project = Depends(get_project_for_user)
) -> Any:
    """
    List all assigned members of a project.
    """
    return (
        db.query(ProjectMember)
        .filter(ProjectMember.project_id == project_id)
        .order_by(ProjectMember.joined_at.asc())
        .all()
    )


@router.post("/{project_id}/members", response_model=ProjectMemberOut, status_code=status.HTTP_201_CREATED)
def add_project_member(
    project_id: int,
    member_in: ProjectMemberCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user),
    request: Request = None,
) -> Any:
    """
    Assign an existing user (e.g. Developer or PM) to a project by email.
    Only the project owner or an Admin can manage project membership.
    """
    if current_user.role != UserRole.ADMIN and project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only project owner or admin can manage team members")

    target_user = db.query(User).filter(User.email == member_in.email).first()
    if not target_user:
        raise HTTPException(status_code=404, detail=f"No user registered with email '{member_in.email}'")
    if not target_user.is_active:
        raise HTTPException(status_code=400, detail="Cannot add a deactivated user to a project")
    if target_user.id == project.owner_id:
        raise HTTPException(status_code=400, detail="Project owner already has full access")

    existing = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == target_user.id
    ).first()
    if existing:
        existing.role = member_in.role
        record_audit_event(
            db,
            action="project.member_role_updated",
            resource_type="project_member",
            actor=current_user,
            project_id=project_id,
            resource_id=target_user.id,
            request=request,
            details={"member_email": target_user.email, "role": member_in.role.value},
        )
        db.commit()
        db.refresh(existing)
        return existing

    member = ProjectMember(
        project_id=project_id,
        user_id=target_user.id,
        role=member_in.role
    )
    db.add(member)
    record_audit_event(
        db,
        action="project.member_added",
        resource_type="project_member",
        actor=current_user,
        project_id=project_id,
        resource_id=target_user.id,
        request=request,
        details={"member_email": target_user.email, "role": member_in.role.value},
    )
    email_service.send_email(
        to_email=target_user.email,
        subject=f"Added to ProtoGen Project: {project.name}",
        body_text=f"You have been assigned to '{project.name}' as {member_in.role.value}.",
    )
    db.commit()
    db.refresh(member)
    return member


@router.delete("/{project_id}/members/{member_user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_project_member(
    project_id: int,
    member_user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user),
    request: Request = None,
) -> None:
    """
    Remove a member from a project.
    """
    if current_user.role != UserRole.ADMIN and project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only project owner or admin can remove team members")

    member = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == member_user_id
    ).first()
    if not member:
        raise HTTPException(status_code=404, detail="Project member not found")

    record_audit_event(
        db,
        action="project.member_removed",
        resource_type="project_member",
        actor=current_user,
        project_id=project_id,
        resource_id=member_user_id,
        request=request,
    )
    db.delete(member)
    db.commit()
    return None


@router.get("/{project_id}/comments", response_model=List[ProjectCommentOut])
def list_project_comments(
    project_id: int,
    db: Session = Depends(get_db),
    project: Project = Depends(get_project_for_user),
) -> Any:
    """List stakeholder review comments for a project."""
    return (
        db.query(ProjectComment)
        .filter(ProjectComment.project_id == project_id)
        .order_by(ProjectComment.created_at.desc())
        .all()
    )


@router.post("/{project_id}/comments", response_model=ProjectCommentOut, status_code=status.HTTP_201_CREATED)
def add_project_comment(
    project_id: int,
    comment_in: ProjectCommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user),
) -> Any:
    """Add a review comment to a project section (requirements, architecture, prototype, general)."""
    allowed_sections = {"general", "requirements", "architecture", "modules", "stories", "database", "prototype"}
    section = comment_in.section.strip().lower()
    if section not in allowed_sections:
        section = "general"

    comment = ProjectComment(
        project_id=project_id,
        author_id=current_user.id,
        section=section,
        body=comment_in.body,
        is_resolved=False,
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


@router.patch("/{project_id}/comments/{comment_id}/resolve", response_model=ProjectCommentOut)
def toggle_comment_resolved(
    project_id: int,
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user),
) -> Any:
    """Toggle resolved state on a project review comment."""
    comment = (
        db.query(ProjectComment)
        .filter(ProjectComment.id == comment_id, ProjectComment.project_id == project_id)
        .first()
    )
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")

    comment.is_resolved = not bool(comment.is_resolved)
    db.commit()
    db.refresh(comment)
    return comment


@router.post("/{project_id}/approve", response_model=ProjectOut)
def approve_project_specification(
    project_id: int,
    approval: Optional[SpecApprovalRequest] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user),
    request: Request = None,
) -> Any:
    """Formally sign off and mark project specification as SPEC_APPROVED (Owner, PM, or Admin)."""
    if current_user.role == UserRole.DEVELOPER and project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only project owner, PM, or admin can approve specifications")

    project.status = ProjectStatus.SPEC_APPROVED
    note_text = (approval.note.strip() if approval and approval.note else "") or "Specification formally approved."
    signoff_comment = ProjectComment(
        project_id=project_id,
        author_id=current_user.id,
        section="architecture",
        body=f"[SPEC APPROVED] {note_text}",
        is_resolved=True,
    )
    db.add(project)
    db.add(signoff_comment)
    record_audit_event(
        db,
        action="project.spec_approved",
        resource_type="project",
        actor=current_user,
        project_id=project_id,
        resource_id=project_id,
        request=request,
        details={"note": note_text},
    )
    db.commit()
    db.refresh(project)
    return project


@router.get("/{project_id}/activity")
def get_project_activity_feed(
    project_id: int,
    limit: Annotated[int, Query(ge=1, le=100)] = 40,
    db: Session = Depends(get_db),
    project: Project = Depends(get_project_for_user),
) -> Any:
    """Unified chronological activity timeline across audit events, comments, and AI runs."""
    items = []
    for a in db.query(AuditLog).filter(AuditLog.project_id == project_id).order_by(AuditLog.created_at.desc()).limit(limit).all():
        items.append({
            "kind": "audit",
            "title": a.action,
            "actor": a.actor_email or "System",
            "detail": a.details or {},
            "timestamp": a.created_at.isoformat() if a.created_at else "",
        })
    for c in db.query(ProjectComment).filter(ProjectComment.project_id == project_id).order_by(ProjectComment.created_at.desc()).limit(limit).all():
        author_label = c.author.full_name or c.author.email if c.author else f"User #{c.author_id}"
        items.append({
            "kind": "comment",
            "title": f"Comment on {c.section}",
            "actor": author_label,
            "detail": {"body": c.body, "resolved": bool(c.is_resolved)},
            "timestamp": c.created_at.isoformat() if c.created_at else "",
        })
    for h in db.query(AIInteractionHistory).filter(AIInteractionHistory.project_id == project_id).order_by(AIInteractionHistory.created_at.desc()).limit(limit).all():
        items.append({
            "kind": "ai",
            "title": h.prompt_type,
            "actor": h.model_used or "AI Engine",
            "detail": {"instruction": h.instruction, "status": h.status},
            "timestamp": h.created_at.isoformat() if h.created_at else "",
        })

    items.sort(key=lambda x: x["timestamp"], reverse=True)
    return items[:limit]


@router.post("/{project_id}/integrations/jira-sync")
async def trigger_jira_sync(
    project_id: int,
    sync_in: JiraSyncRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user),
    request: Request = None,
) -> Any:
    """Prepare or push user stories to Jira REST API."""
    stories = db.query(UserStory).filter(UserStory.project_id == project_id).order_by(UserStory.id.asc()).all()
    result = await sync_stories_to_jira(
        project=project,
        stories=stories,
        base_url=sync_in.base_url,
        project_key=sync_in.project_key,
        email=sync_in.email,
        api_token=sync_in.api_token,
    )
    record_audit_event(
        db,
        action="project.jira_synced",
        resource_type="project",
        actor=current_user,
        project_id=project_id,
        resource_id=project_id,
        request=request,
        details={"project_key": sync_in.project_key, "mode": result.get("mode"), "issue_count": result.get("issue_count")},
        commit=True,
    )
    return result


@router.post("/{project_id}/integrations/github-push")
def prepare_github_push(
    project_id: int,
    push_in: GitHubPushRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user),
    request: Request = None,
) -> Any:
    """Prepare a GitHub repository commit tree manifest for the generated starter monorepo."""
    proto = db.query(Prototype).filter(Prototype.project_id == project_id).first()
    schema = db.query(DatabaseSchema).filter(DatabaseSchema.project_id == project_id).first()
    modules = db.query(SoftwareModule).filter(SoftwareModule.project_id == project_id).all()
    files = prepare_github_commit_files(project, proto, schema, modules)

    record_audit_event(
        db,
        action="project.github_export_prepared",
        resource_type="project",
        actor=current_user,
        project_id=project_id,
        resource_id=project_id,
        request=request,
        details={"repo": push_in.repo_full_name, "branch": push_in.branch, "file_count": len(files)},
        commit=True,
    )
    return {
        "mode": "dry_run_manifest" if not push_in.token else "ready_to_push",
        "repo_full_name": push_in.repo_full_name,
        "branch": push_in.branch,
        "commit_message": push_in.commit_message,
        "file_count": len(files),
        "files": files,
    }
