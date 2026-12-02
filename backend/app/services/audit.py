from typing import Any, Dict, Optional
from fastapi import Request
from sqlalchemy.orm import Session

from backend.app.models import AuditLog, User


def record_audit_event(
    db: Session,
    *,
    action: str,
    resource_type: str,
    actor: Optional[User] = None,
    project_id: Optional[int] = None,
    resource_id: Optional[Any] = None,
    request: Optional[Request] = None,
    details: Optional[Dict[str, Any]] = None,
    commit: bool = False,
) -> AuditLog:
    """Append an immutable compliance audit entry without mutating existing audit rows."""
    ip_address: Optional[str] = None
    request_id: Optional[str] = None
    if request is not None:
        if request.client:
            ip_address = request.client.host
        request_id = getattr(getattr(request, "state", None), "request_id", None)

    entry = AuditLog(
        actor_user_id=actor.id if actor else None,
        actor_email=actor.email if actor else None,
        project_id=project_id,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id is not None else None,
        ip_address=ip_address,
        request_id=request_id,
        details=details or {},
    )
    db.add(entry)
    if commit:
        db.commit()
        db.refresh(entry)
    return entry
