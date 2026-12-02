from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, field_validator
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models import Project, ProjectComment, Prototype
from backend.app.services.ai_service import ai_service

router = APIRouter()


class PublicFeedbackCreate(BaseModel):
    guest_name: str
    section: str = "prototype"
    body: str

    @field_validator("guest_name")
    @classmethod
    def validate_guest_name(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 2:
            raise ValueError("Name must be at least 2 characters")
        return cleaned[:80]

    @field_validator("body")
    @classmethod
    def validate_body(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Feedback cannot be empty")
        return cleaned[:1000]


@router.get("/prototypes/{share_token}", response_model=dict)
def get_shared_prototype(share_token: str, db: Session = Depends(get_db)) -> Any:
    """Public read-only endpoint returning a shared prototype preview."""
    proto = (
        db.query(Prototype)
        .filter(Prototype.share_token == share_token, Prototype.share_enabled.is_(True))
        .first()
    )
    if not proto:
        raise HTTPException(status_code=404, detail="Shared prototype link is invalid or disabled")

    project = db.query(Project).filter(Project.id == proto.project_id).first()
    screens = proto.screens_spec or []
    return {
        "project_name": project.name if project else proto.name,
        "project_category": project.category if project else "Web Application",
        "version": proto.current_version,
        "screens": screens,
        "test_suite": ai_service.verify_prototype_health(screens),
    }


@router.get("/prototypes/{share_token}/comments", response_model=List[dict])
def list_shared_prototype_comments(share_token: str, db: Session = Depends(get_db)) -> Any:
    """List external client feedback notes for a shared prototype."""
    proto = (
        db.query(Prototype)
        .filter(Prototype.share_token == share_token, Prototype.share_enabled.is_(True))
        .first()
    )
    if not proto:
        raise HTTPException(status_code=404, detail="Shared prototype link is invalid or disabled")

    rows = (
        db.query(ProjectComment)
        .filter(
            ProjectComment.project_id == proto.project_id,
            ProjectComment.body.like("[External Reviewer:%"),
        )
        .order_by(ProjectComment.created_at.desc())
        .limit(50)
        .all()
    )
    return [
        {
            "id": r.id,
            "section": r.section,
            "body": r.body,
            "is_resolved": bool(r.is_resolved),
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in rows
    ]


@router.post("/prototypes/{share_token}/comments", response_model=dict, status_code=status.HTTP_201_CREATED)
def add_shared_prototype_comment(
    share_token: str,
    feedback: PublicFeedbackCreate,
    db: Session = Depends(get_db),
) -> Any:
    """Allow an external stakeholder viewing a shared prototype to post feedback."""
    proto = (
        db.query(Prototype)
        .filter(Prototype.share_token == share_token, Prototype.share_enabled.is_(True))
        .first()
    )
    if not proto:
        raise HTTPException(status_code=404, detail="Shared prototype link is invalid or disabled")

    project = db.query(Project).filter(Project.id == proto.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    comment = ProjectComment(
        project_id=project.id,
        author_id=project.owner_id,
        section="prototype",
        body=f"[External Reviewer: {feedback.guest_name}] {feedback.body}",
        is_resolved=False,
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return {
        "id": comment.id,
        "section": comment.section,
        "body": comment.body,
        "is_resolved": bool(comment.is_resolved),
        "created_at": comment.created_at.isoformat() if comment.created_at else None,
    }
