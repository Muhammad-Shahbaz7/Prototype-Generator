from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.security import verify_password, get_password_hash, create_access_token
from backend.app.models import User, UserRole
from backend.app.schemas.user import UserCreate, UserOut, UserUpdate
from backend.app.schemas.token import Token
from backend.app.api.deps import get_current_user, require_roles

router = APIRouter()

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
    return {
        "access_token": access_token,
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
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)) -> Any:
    """
    OAuth2 compatible token login, retrieve access token for future authentication.
    """
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Account is deactivated")

    role_str = user.role.value if hasattr(user.role, 'value') else str(user.role)
    access_token = create_access_token(subject=user.id, role=role_str)
    return {
        "access_token": access_token,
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
    current_user: User = Depends(require_roles(UserRole.ADMIN))
) -> Any:
    """
    Admin-only: Change user role (Admin, Project Manager, Developer).
    """
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")
    try:
        target_user.role = UserRole(new_role)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid role '{new_role}'. Allowed: admin, project_manager, developer")
    
    db.commit()
    db.refresh(target_user)
    return target_user

@router.put("/users/{user_id}/status", response_model=UserOut)
def toggle_user_status(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN))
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
    from backend.app.models import Project, Prototype, AIInteractionHistory
    total_users = db.query(User).count()
    total_projects = db.query(Project).count()
    total_prototypes = db.query(Prototype).count()
    total_ai_queries = db.query(AIInteractionHistory).count()
    
    return {
        "total_users": total_users,
        "total_projects": total_projects,
        "total_prototypes": total_prototypes,
        "total_ai_queries": total_ai_queries,
        "role_breakdown": {
            "admin": db.query(User).filter(User.role == UserRole.ADMIN).count(),
            "project_manager": db.query(User).filter(User.role == UserRole.PROJECT_MANAGER).count(),
            "developer": db.query(User).filter(User.role == UserRole.DEVELOPER).count(),
        }
    }
