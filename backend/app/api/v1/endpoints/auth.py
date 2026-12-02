from datetime import datetime, timezone
import logging
from typing import List, Any, Optional, Annotated
from fastapi import APIRouter, Body, Depends, HTTPException, Query, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from jose import JWTError
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.core.database import get_db
from backend.app.core.middleware import login_tracker
from backend.app.core.redis_store import state_store
from backend.app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    create_password_reset_token,
    decode_token,
)
from backend.app.models import AuditLog, User, UserRole, RevokedToken
from backend.app.schemas.user import UserCreate, UserOut, UserUpdate
from backend.app.schemas.project import AuditLogOut
from backend.app.schemas.token import (
    Token,
    RefreshTokenRequest,
    LogoutRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
)
from backend.app.services.audit import record_audit_event
from backend.app.services.mailer import email_service
from backend.app.api.deps import get_current_user, oauth2_scheme, require_roles

router = APIRouter()
logger = logging.getLogger("app.auth")


def _revoke_token_payload(db: Session, payload: dict, user_id: int) -> None:
    jti = payload.get("jti")
    if not jti:
        return
    if db.query(RevokedToken.id).filter(RevokedToken.jti == jti).first() is not None:
        return
    exp_ts = payload.get("exp")
    if isinstance(exp_ts, (int, float)):
        expires_at = datetime.fromtimestamp(exp_ts, tz=timezone.utc).replace(tzinfo=None)
    else:
        expires_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.add(RevokedToken(jti=str(jti), user_id=user_id, expires_at=expires_at))
    state_store.set_flag(f"revoked:{jti}", "1", ttl_seconds=86400)

@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate, db: Session = Depends(get_db)) -> Any:
    """
    Register a new user (Admin, Project Manager, or Developer).
    """
    existing_user = db.query(User).filter(User.email == user_in.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email address already exists."
        )

    # Enforce Single Admin Rule: Only 1 Admin can be registered publicly.
    if user_in.role == UserRole.ADMIN:
        existing_admin = db.query(User).filter(User.role == UserRole.ADMIN).first()
        if existing_admin:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="An Administrator account is already registered. New accounts must register as Project Manager or Developer. The existing Administrator can grant admin privileges from the Admin Console."
            )

    role_to_assign = user_in.role or UserRole.PROJECT_MANAGER

    user = User(
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
        full_name=user_in.full_name,
        role=role_to_assign,
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    role_str = user.role.value if hasattr(user.role, 'value') else str(user.role)
    access_token = create_access_token(subject=user.id, role=role_str)
    refresh_token = create_refresh_token(subject=user.id, role=role_str)
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": user
    }

@router.get("/admin-exists")
def check_admin_exists(db: Session = Depends(get_db)) -> Any:
    """
    Public check: Returns true if at least one Admin account already exists.
    """
    has_admin = db.query(User).filter(User.role == UserRole.ADMIN).first() is not None
    return {"admin_exists": has_admin}

@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
    request: Request = None,
) -> Any:
    """
    OAuth2 compatible token login, retrieve access token for future authentication.
    """
    normalized_email = form_data.username.strip().lower()
    retry_after = login_tracker.check_locked(normalized_email)
    if retry_after > 0:
        record_audit_event(
            db,
            action="auth.login_locked",
            resource_type="user",
            resource_id=normalized_email,
            request=request,
            details={"retry_after_seconds": retry_after},
            commit=True,
        )
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Account temporarily locked due to repeated failed login attempts. Try again in {retry_after}s.",
            headers={"Retry-After": str(retry_after)},
        )

    user = db.query(User).filter(User.email == normalized_email).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        lockout = login_tracker.record_failure(normalized_email)
        record_audit_event(
            db,
            action="auth.login_failed",
            resource_type="user",
            resource_id=normalized_email,
            request=request,
            details={"locked_out": lockout > 0},
            commit=True,
        )
        if lockout > 0:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Too many failed login attempts. Account locked for {lockout}s.",
                headers={"Retry-After": str(lockout)},
            )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Account is deactivated")

    login_tracker.clear(normalized_email)
    role_str = user.role.value if hasattr(user.role, 'value') else str(user.role)
    access_token = create_access_token(subject=user.id, role=role_str)
    refresh_token = create_refresh_token(subject=user.id, role=role_str)
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": user
    }

@router.get("/me", response_model=UserOut)
def get_current_user_profile(current_user: User = Depends(get_current_user)) -> Any:
    """
    Get current logged-in user profile.
    """
    return current_user

@router.put("/me", response_model=UserOut)
def update_profile(
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Update profile details for current user (FR-01: profile, email, password update).
    """
    if user_update.email is not None and user_update.email.strip():
        new_email = user_update.email.strip().lower()
        if new_email != current_user.email:
            existing = db.query(User).filter(User.email == new_email).first()
            if existing:
                raise HTTPException(status_code=400, detail="A user with this email address already exists.")
            current_user.email = new_email

    if user_update.full_name is not None and user_update.full_name.strip():
        current_user.full_name = user_update.full_name.strip()

    if user_update.password is not None and user_update.password.strip():
        current_user.hashed_password = get_password_hash(user_update.password.strip())

    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return current_user

@router.get("/users", response_model=List[UserOut])
def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN))
) -> Any:
    """
    List all registered users (Admin only - SRS Section 3).
    """
    return db.query(User).order_by(User.id.asc()).all()

@router.put("/users/{user_id}/role", response_model=UserOut)
def update_user_role(
    user_id: int,
    new_role: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    request: Request = None,
) -> Any:
    """
    Admin-only: Change user role (Admin, Project Manager, Developer).
    """
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")
    old_role = target_user.role.value if hasattr(target_user.role, "value") else str(target_user.role)
    try:
        target_user.role = UserRole(new_role)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid role '{new_role}'. Allowed: admin, project_manager, developer")

    record_audit_event(
        db,
        action="user.role_changed",
        resource_type="user",
        actor=current_user,
        resource_id=target_user.id,
        request=request,
        details={"target_email": target_user.email, "from_role": old_role, "to_role": new_role},
    )
    db.commit()
    db.refresh(target_user)
    return target_user

@router.put("/users/{user_id}/status", response_model=UserOut)
def toggle_user_status(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    request: Request = None,
) -> Any:
    """
    Admin-only: Toggle user active / deactivated status.
    """
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot deactivate your own active admin account")
    
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    target_user.is_active = not target_user.is_active
    record_audit_event(
        db,
        action="user.status_toggled",
        resource_type="user",
        actor=current_user,
        resource_id=target_user.id,
        request=request,
        details={"target_email": target_user.email, "is_active": target_user.is_active},
    )
    db.commit()
    db.refresh(target_user)
    return target_user

@router.get("/system/stats")
def get_system_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN))
) -> Any:
    """
    Admin-only: System-wide metrics, project counts, and activity breakdown (SRS Section 3).
    """
    from backend.app.models import Project, Prototype, AIInteractionHistory, ProjectStatus
    total_users = db.query(User).count()
    total_projects = db.query(Project).count()
    total_prototypes = db.query(Prototype).count()
    total_ai_queries = db.query(AIInteractionHistory).count()
    approved_specs = db.query(Project).filter(Project.status == ProjectStatus.SPEC_APPROVED).count()
    shared_prototypes = db.query(Prototype).filter(Prototype.share_enabled.is_(True)).count()

    return {
        "total_users": total_users,
        "total_projects": total_projects,
        "total_prototypes": total_prototypes,
        "total_ai_queries": total_ai_queries,
        "approved_specs": approved_specs,
        "shared_prototypes": shared_prototypes,
        "role_breakdown": {
            "admin": db.query(User).filter(User.role == UserRole.ADMIN).count(),
            "project_manager": db.query(User).filter(User.role == UserRole.PROJECT_MANAGER).count(),
            "developer": db.query(User).filter(User.role == UserRole.DEVELOPER).count(),
        }
    }


@router.post("/refresh", response_model=Token)
def refresh_access_token(
    request: RefreshTokenRequest,
    db: Session = Depends(get_db),
) -> Any:
    """Exchange a valid refresh token for a rotated access + refresh token pair."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired refresh token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_token(request.refresh_token)
        if payload.get("type") != "refresh" or not payload.get("sub"):
            raise credentials_exception
        user_id = int(payload["sub"])
    except (JWTError, ValueError):
        raise credentials_exception

    jti = payload.get("jti")
    if jti and db.query(RevokedToken.id).filter(RevokedToken.jti == jti).first() is not None:
        raise credentials_exception

    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise credentials_exception

    # Rotate refresh token by revoking the presented one
    _revoke_token_payload(db, payload, user.id)
    db.commit()

    role_str = user.role.value if hasattr(user.role, "value") else str(user.role)
    return {
        "access_token": create_access_token(subject=user.id, role=role_str),
        "refresh_token": create_refresh_token(subject=user.id, role=role_str),
        "token_type": "bearer",
        "user": user,
    }


@router.post("/logout")
def logout(
    body: Optional[LogoutRequest] = Body(default=None),
    token: str = Depends(oauth2_scheme),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Revoke the active access token (and optional refresh token)."""
    try:
        access_payload = decode_token(token)
        _revoke_token_payload(db, access_payload, current_user.id)
    except JWTError:
        pass

    if body and body.refresh_token:
        try:
            refresh_payload = decode_token(body.refresh_token)
            if str(refresh_payload.get("sub")) == str(current_user.id):
                _revoke_token_payload(db, refresh_payload, current_user.id)
        except JWTError:
            pass

    db.commit()
    return {"message": "Signed out and session tokens revoked"}


@router.post("/forgot-password")
def forgot_password(
    request_body: ForgotPasswordRequest,
    db: Session = Depends(get_db),
    request: Request = None,
) -> Any:
    """Issue a short-lived password reset token without leaking account existence."""
    user = db.query(User).filter(User.email == request_body.email).first()
    issued_token: Optional[str] = None
    if user and user.is_active:
        issued_token = create_password_reset_token(subject=user.id)
        email_service.send_email(
            to_email=user.email,
            subject="ProtoGen Password Reset Instructions",
            body_text=(
                f"Use the following password reset token within {settings.PASSWORD_RESET_EXPIRE_MINUTES} minutes:\n\n"
                f"{issued_token}\n"
            ),
        )
        record_audit_event(
            db,
            action="auth.password_reset_requested",
            resource_type="user",
            actor=user,
            resource_id=user.id,
            request=request,
            commit=True,
        )
        logger.info("Password reset token generated for user_id=%s", user.id)

    response = {
        "message": "If an account exists for that email, reset instructions have been issued.",
        "expires_in_minutes": settings.PASSWORD_RESET_EXPIRE_MINUTES,
    }
    if settings.ENVIRONMENT.lower() != "production" and issued_token:
        response["reset_token"] = issued_token
    return response


@router.post("/reset-password")
def reset_password(
    request_body: ResetPasswordRequest,
    db: Session = Depends(get_db),
    request: Request = None,
) -> Any:
    """Verify a password reset token, update password, and revoke the reset token."""
    invalid_exc = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Invalid or expired password reset token",
    )
    try:
        payload = decode_token(request_body.token)
        if payload.get("type") != "password_reset" or not payload.get("sub"):
            raise invalid_exc
        user_id = int(payload["sub"])
    except (JWTError, ValueError):
        raise invalid_exc

    jti = payload.get("jti")
    if jti and db.query(RevokedToken.id).filter(RevokedToken.jti == jti).first() is not None:
        raise invalid_exc

    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise invalid_exc

    user.hashed_password = get_password_hash(request_body.new_password)
    _revoke_token_payload(db, payload, user.id)
    record_audit_event(
        db,
        action="auth.password_reset_completed",
        resource_type="user",
        actor=user,
        resource_id=user.id,
        request=request,
    )
    db.add(user)
    db.commit()
    return {"message": "Password has been reset successfully. You can now sign in."}


@router.get("/audit-logs", response_model=List[AuditLogOut])
def list_audit_logs(
    action: Annotated[Optional[str], Query(description="Filter by audit action prefix or name")] = None,
    resource_type: Annotated[Optional[str], Query(description="Filter by resource type (user, project, prototype)")] = None,
    actor_user_id: Annotated[Optional[int], Query(description="Filter by actor user ID")] = None,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
) -> Any:
    """Admin-only immutable compliance audit log feed."""
    query = db.query(AuditLog)
    if action and action.strip():
        query = query.filter(AuditLog.action.ilike(f"%{action.strip()}%"))
    if resource_type and resource_type.strip():
        query = query.filter(AuditLog.resource_type == resource_type.strip())
    if actor_user_id is not None:
        query = query.filter(AuditLog.actor_user_id == actor_user_id)
    return query.order_by(AuditLog.created_at.desc(), AuditLog.id.desc()).offset(skip).limit(limit).all()
