import re
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_user
from backend.app.core.database import get_db
from backend.app.models import Organization, User, UserRole
from backend.app.schemas.project import OrganizationCreate, OrganizationOut
from backend.app.services.audit import record_audit_event

router = APIRouter()


def _slugify_org(name: str, db: Session) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", (name or "workspace").strip().lower()).strip("-") or "workspace"
    slug = base[:80]
    suffix = 1
    while db.query(Organization.id).filter(Organization.slug == slug).first() is not None:
        suffix += 1
        slug = f"{base[:72]}-{suffix}"
    return slug


@router.get("/", response_model=List[OrganizationOut])
def list_organizations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """List organizations visible to the authenticated user."""
    if current_user.role == UserRole.ADMIN:
        return db.query(Organization).order_by(Organization.created_at.desc()).all()
    return (
        db.query(Organization)
        .filter(Organization.owner_id == current_user.id)
        .order_by(Organization.created_at.desc())
        .all()
    )


@router.post("/", response_model=OrganizationOut, status_code=status.HTTP_201_CREATED)
def create_organization(
    org_in: OrganizationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    request: Request = None,
) -> Any:
    """Create a multi-tenant organization workspace with an optional AI token budget."""
    if current_user.role == UserRole.DEVELOPER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only Project Managers and Administrators can create organizations.",
        )
    name = (org_in.name or "").strip()
    if not name:
        raise HTTPException(status_code=400, detail="Organization name is required")

    org = Organization(
        name=name,
        slug=_slugify_org(name, db),
        owner_id=current_user.id,
        ai_token_budget=max(0, int(org_in.ai_token_budget or 0)),
    )
    db.add(org)
    db.flush()
    record_audit_event(
        db,
        action="organization.created",
        resource_type="organization",
        actor=current_user,
        resource_id=org.id,
        request=request,
        details={"name": org.name, "slug": org.slug, "ai_token_budget": org.ai_token_budget},
    )
    db.commit()
    db.refresh(org)
    return org
