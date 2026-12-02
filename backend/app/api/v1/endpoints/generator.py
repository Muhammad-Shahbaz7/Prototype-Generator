import json
import secrets
from typing import Any, List, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel

from backend.app.core.config import settings
from backend.app.core.database import get_db
from backend.app.models import (
    GenerationJob,
    Organization,
    Project, Requirement, SoftwareModule, UserStory, 
    DatabaseSchema, Prototype, PrototypeVersion, AIInteractionHistory, 
    User, ProjectStatus, UserRole
)
from backend.app.api.deps import get_current_user, get_project_for_user
from backend.app.schemas.project import GenerationJobOut
from backend.app.services.ai_service import ai_service
from backend.app.services.audit import record_audit_event

router = APIRouter()


def _enforce_project_token_budget(db: Session, project: Project) -> None:
    """Ensure cumulative project LLM token consumption remains within configured budget."""
    budget = settings.PROJECT_AI_TOKEN_BUDGET
    if project.organization_id:
        org = db.query(Organization).filter(Organization.id == project.organization_id).first()
        if org and org.ai_token_budget and org.ai_token_budget > 0:
            budget = org.ai_token_budget

    if not budget or budget <= 0:
        return

    histories = (
        db.query(AIInteractionHistory.response_payload)
        .filter(AIInteractionHistory.project_id == project.id)
        .all()
    )
    used_tokens = 0
    for (payload,) in histories:
        if isinstance(payload, dict):
            telemetry = payload.get("telemetry")
            if isinstance(telemetry, dict):
                used_tokens += int(telemetry.get("total_tokens") or 0)

    if used_tokens >= budget:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=f"AI token budget exhausted ({used_tokens}/{budget} tokens used).",
        )

class ModificationRequest(BaseModel):
    instruction: str

class VisualScreensUpdate(BaseModel):
    screens: List[Dict[str, Any]]
    summary: Optional[str] = "Visual screen customization"

class ClarificationInput(BaseModel):
    answers: Dict[str, str]

class UserStoryUpdate(BaseModel):
    title: Optional[str] = None
    user_role: Optional[str] = None
    action: Optional[str] = None
    benefit: Optional[str] = None
    priority: Optional[str] = None
    acceptance_criteria: Optional[List[str]] = None

@router.post("/{project_id}/ai/analyze", response_model=dict)
async def analyze_project_requirements(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    """
    FR-04: AI Requirements Analysis Engine.
    """
    req = db.query(Requirement).filter(Requirement.project_id == project_id).first()
    if not req or not req.raw_input:
        raise HTTPException(status_code=400, detail="Please provide project requirements or description before running AI analysis.")

    _enforce_project_token_budget(db, project)

    # Run AI Analysis
    analysis = await ai_service.analyze_requirements(
        project_title=project.name,
        project_category=project.category,
        raw_text=req.raw_input,
        problem_statement=req.problem_statement,
        target_audience=req.target_audience
    )

    # Save to Requirement model
    req.project_purpose = analysis.get("project_purpose", "")
    req.business_objectives = analysis.get("business_objectives", [])
    req.user_roles_identified = analysis.get("user_roles", [])
    req.functional_requirements = analysis.get("functional_requirements", [])
    req.non_functional_requirements = analysis.get("non_functional_requirements", [])
    req.business_rules = analysis.get("business_rules", [])
    req.system_constraints = analysis.get("system_constraints", [])
    req.clarification_questions = analysis.get("clarification_questions", [])
    req.implementation_guide = analysis.get("implementation_guide", {})

    project.status = ProjectStatus.ANALYZING

    # Record interaction history (FR-14)
    history = AIInteractionHistory(
        project_id=project_id,
        instruction="Analyze requirements",
        prompt_type="requirement_analysis",
        model_used=ai_service.model_name,
        response_payload={**analysis, "telemetry": ai_service.last_usage}
    )
    db.add(history)
    db.commit()

    return analysis

@router.post("/{project_id}/ai/clarify", response_model=dict)
async def clarify_project_requirements(
    project_id: int,
    clarification: ClarificationInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    """
    In-box Interactive Clarification & AI Re-Analysis Engine.
    Allows user to answer AI clarification questions and re-synthesizes architecture.
    """
    req = db.query(Requirement).filter(Requirement.project_id == project_id).first()
    if not req or not req.raw_input:
        raise HTTPException(status_code=400, detail="Please provide project requirements before answering clarification questions.")

    analysis = await ai_service.analyze_requirements(
        project_title=project.name,
        project_category=project.category,
        raw_text=req.raw_input,
        problem_statement=req.problem_statement,
        target_audience=req.target_audience,
        clarification_answers=clarification.answers
    )

    req.project_purpose = analysis.get("project_purpose", "")
    req.business_objectives = analysis.get("business_objectives", [])
    req.user_roles_identified = analysis.get("user_roles", [])
    req.functional_requirements = analysis.get("functional_requirements", [])
    req.non_functional_requirements = analysis.get("non_functional_requirements", [])
    req.business_rules = analysis.get("business_rules", [])
    req.system_constraints = analysis.get("system_constraints", [])
    req.clarification_questions = analysis.get("clarification_questions", [])
    req.implementation_guide = analysis.get("implementation_guide", {})

    project.status = ProjectStatus.ANALYZING

    history = AIInteractionHistory(
        project_id=project_id,
        instruction=f"Refine requirements with {len(clarification.answers)} answers",
        prompt_type="clarification_refinement",
        model_used=ai_service.model_name,
        response_payload={**analysis, "telemetry": ai_service.last_usage}
    )
    db.add(history)
    db.commit()

    return analysis

@router.post("/{project_id}/ai/modules", response_model=list)
async def generate_modules(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    """
    FR-05: AI Module and Feature Generator.
    """
    req = db.query(Requirement).filter(Requirement.project_id == project_id).first()
    analysis_data = {
        "user_roles": req.user_roles_identified if req else [],
        "functional_requirements": req.functional_requirements if req else []
    }

    modules_data = await ai_service.generate_modules(project.name, analysis_data)

    # Clear previous modules & insert new
    db.query(SoftwareModule).filter(SoftwareModule.project_id == project_id).delete()
    for idx, mod in enumerate(modules_data):
        db_mod = SoftwareModule(
            project_id=project_id,
            name=mod.get("name", f"Module {idx+1}"),
            description=mod.get("description", ""),
            key_features=mod.get("key_features", []),
            inputs=mod.get("inputs", []),
            outputs=mod.get("outputs", []),
            permissions=mod.get("permissions", []),
            dependencies=mod.get("dependencies", []),
            order_index=idx
        )
        db.add(db_mod)

    db.add(AIInteractionHistory(
        project_id=project_id,
        instruction=f"Generate architecture modules for {project.name}",
        prompt_type="module_generation",
        model_used=ai_service.model_name,
        response_payload={"module_count": len(modules_data), "telemetry": ai_service.last_usage},
    ))
    db.commit()
    all_modules = db.query(SoftwareModule).filter(SoftwareModule.project_id == project_id).order_by(SoftwareModule.order_index).all()
    return [
        {
            "id": m.id,
            "project_id": m.project_id,
            "name": m.name,
            "description": m.description,
            "key_features": m.key_features or [],
            "inputs": m.inputs or [],
            "outputs": m.outputs or [],
            "permissions": m.permissions or [],
            "dependencies": m.dependencies or [],
            "order_index": m.order_index
        }
        for m in all_modules
    ]

@router.get("/{project_id}/modules", response_model=list)
def get_project_modules(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    modules = db.query(SoftwareModule).filter(SoftwareModule.project_id == project_id).order_by(SoftwareModule.order_index).all()
    return [
        {
            "id": m.id,
            "project_id": m.project_id,
            "name": m.name,
            "description": m.description,
            "key_features": m.key_features or [],
            "inputs": m.inputs or [],
            "outputs": m.outputs or [],
            "permissions": m.permissions or [],
            "dependencies": m.dependencies or [],
            "order_index": m.order_index
        }
        for m in modules
    ]

@router.post("/{project_id}/ai/stories", response_model=list)
async def generate_user_stories(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    """
    FR-06: User Story Generator.
    """
    modules = db.query(SoftwareModule).filter(SoftwareModule.project_id == project_id).all()
    req = db.query(Requirement).filter(Requirement.project_id == project_id).first()
    user_roles = req.user_roles_identified if req else []

    mods_dict = [{"name": m.name, "description": m.description} for m in modules]
    stories_data = await ai_service.generate_user_stories(project.name, mods_dict, user_roles)

    # Save to database
    db.query(UserStory).filter(UserStory.project_id == project_id).delete()
    for st in stories_data:
        db_story = UserStory(
            project_id=project_id,
            module_name=st.get("module_name", ""),
            title=st.get("title", "User Story"),
            user_role=st.get("user_role", "User"),
            action=st.get("action", ""),
            benefit=st.get("benefit", ""),
            acceptance_criteria=st.get("acceptance_criteria", []),
            priority=st.get("priority", "Medium")
        )
        db.add(db_story)

    db.add(AIInteractionHistory(
        project_id=project_id,
        instruction=f"Generate agile user stories for {project.name}",
        prompt_type="user_story_generation",
        model_used=ai_service.model_name,
        response_payload={"story_count": len(stories_data), "telemetry": ai_service.last_usage},
    ))
    db.commit()
    all_stories = db.query(UserStory).filter(UserStory.project_id == project_id).all()
    return [
        {
            "id": s.id,
            "project_id": s.project_id,
            "title": s.title,
            "module_name": s.module_name,
            "user_role": s.user_role,
            "action": s.action,
            "benefit": s.benefit,
            "acceptance_criteria": s.acceptance_criteria or [],
            "priority": s.priority
        }
        for s in all_stories
    ]

@router.get("/{project_id}/stories", response_model=list)
def get_user_stories(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    stories = db.query(UserStory).filter(UserStory.project_id == project_id).all()
    return [
        {
            "id": s.id,
            "project_id": s.project_id,
            "title": s.title,
            "module_name": s.module_name,
            "user_role": s.user_role,
            "action": s.action,
            "benefit": s.benefit,
            "acceptance_criteria": s.acceptance_criteria or [],
            "priority": s.priority
        }
        for s in stories
    ]

@router.put("/{project_id}/stories/{story_id}", response_model=dict)
def update_user_story(
    project_id: int,
    story_id: int,
    story_update: UserStoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    story = db.query(UserStory).filter(UserStory.id == story_id, UserStory.project_id == project_id).first()
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")

    if story_update.title is not None:
        story.title = story_update.title
    if story_update.user_role is not None:
        story.user_role = story_update.user_role
    if story_update.action is not None:
        story.action = story_update.action
    if story_update.benefit is not None:
        story.benefit = story_update.benefit
    if story_update.priority is not None:
        story.priority = story_update.priority
    if story_update.acceptance_criteria is not None:
        story.acceptance_criteria = story_update.acceptance_criteria

    db.commit()
    return {"message": "User story updated successfully"}

@router.post("/{project_id}/ai/database", response_model=dict)
async def generate_database_schema(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    """
    FR-07: Database Schema & Visual ERD Generator.
    """
    modules = db.query(SoftwareModule).filter(SoftwareModule.project_id == project_id).all()
    mods_dict = [{"name": m.name, "description": m.description} for m in modules]

    schema_data = await ai_service.generate_database_schema(project.name, mods_dict)

    db_schema = db.query(DatabaseSchema).filter(DatabaseSchema.project_id == project_id).first()
    if not db_schema:
        db_schema = DatabaseSchema(
            project_id=project_id,
            schema_name="public",
            tables_spec=schema_data.get("tables", []),
            mermaid_erd=schema_data.get("mermaid_erd", ""),
            sql_ddl=schema_data.get("sql_ddl", "")
        )
        db.add(db_schema)
    else:
        db_schema.tables_spec = schema_data.get("tables", [])
        db_schema.mermaid_erd = schema_data.get("mermaid_erd", "")
        db_schema.sql_ddl = schema_data.get("sql_ddl", "")

    db.add(AIInteractionHistory(
        project_id=project_id,
        instruction=f"Design database schema and ERD for {project.name}",
        prompt_type="database_schema_generation",
        model_used=ai_service.model_name,
        response_payload={"table_count": len(schema_data.get("tables", [])), "telemetry": ai_service.last_usage},
    ))
    db.commit()
    return schema_data

@router.get("/{project_id}/database", response_model=dict)
def get_database_schema(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    db_schema = db.query(DatabaseSchema).filter(DatabaseSchema.project_id == project_id).first()
    if not db_schema:
        return {"tables": [], "mermaid_erd": "", "sql_ddl": ""}
    return {
        "tables": db_schema.tables_spec or [],
        "mermaid_erd": db_schema.mermaid_erd or "",
        "sql_ddl": db_schema.sql_ddl or ""
    }

@router.post("/{project_id}/ai/prototype", response_model=dict)
async def generate_prototype(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    """
    FR-08: AI Prototype Generator.
    """
    try:
        modules = db.query(SoftwareModule).filter(SoftwareModule.project_id == project_id).all()
        mods_dict = [{"name": m.name} for m in modules] if modules else []
        schema = db.query(DatabaseSchema).filter(DatabaseSchema.project_id == project_id).first()
        schema_dict = {"tables": (schema.tables_spec if schema and schema.tables_spec else [])}

        screens = await ai_service.generate_prototype(
            project.name or "Application",
            project.category or "Web Application",
            mods_dict,
            schema_dict
        )
        test_suite = ai_service.verify_prototype_health(screens)

        proto = db.query(Prototype).filter(Prototype.project_id == project_id).first()
        if not proto:
            proto = Prototype(
                project_id=project_id,
                name=f"{project.name} Prototype v1.0",
                current_version=1,
                screens_spec=screens
            )
            db.add(proto)
            db.flush()
        else:
            proto.screens_spec = screens
            proto.current_version = (proto.current_version or 0) + 1
            db.add(proto)
            db.flush()

        # Save version record (FR-13)
        version_num = proto.current_version or 1
        author_name = current_user.full_name or current_user.email or "Project Manager"
        version = PrototypeVersion(
            prototype_id=proto.id,
            version_number=version_num,
            change_summary=f"Initial prototype generated by {author_name}",
            screens_snapshot=screens
        )
        db.add(version)

        try:
            project.status = ProjectStatus.PROTOTYPE_READY
        except Exception:
            pass

        db.add(AIInteractionHistory(
            project_id=project_id,
            instruction=f"Generate interactive prototype v{version_num} for {project.name}",
            prompt_type="prototype_generation",
            model_used=ai_service.model_name,
            response_payload={"version": version_num, "screen_count": len(screens), "telemetry": ai_service.last_usage},
        ))
        db.commit()

        return {
            "prototype_id": proto.id,
            "version": version_num,
            "screens": screens,
            "test_suite": test_suite
        }
    except Exception as e:
        db.rollback()
        import logging, traceback
        logging.getLogger(__name__).error(f"Error in generate_prototype: {traceback.format_exc()}")
        raise HTTPException(
            status_code=500,
            detail=f"Prototype Generation Error: {str(e)}"
        )

@router.get("/{project_id}/prototype", response_model=dict)
def get_prototype(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    proto = db.query(Prototype).filter(Prototype.project_id == project_id).first()
    if not proto:
        return {"screens": [], "version": 0, "test_suite": None, "share_enabled": False, "share_token": None}
    screens = proto.screens_spec or []
    if screens and not screens[0].get("theme"):
        for s in screens:
            s["theme"] = "indigo"
            s["theme_name"] = "Indigo"
        proto.screens_spec = screens
        db.commit()

    test_suite = ai_service.verify_prototype_health(screens)
    return {
        "prototype_id": proto.id,
        "version": proto.current_version,
        "screens": screens,
        "test_suite": test_suite,
        "share_enabled": bool(proto.share_enabled),
        "share_token": proto.share_token if proto.share_enabled else None,
    }


@router.post("/{project_id}/prototype/share", response_model=dict)
def enable_prototype_share(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user),
    request: Request = None,
) -> Any:
    """Enable or retrieve a public read-only share link for this prototype."""
    if current_user.role == UserRole.DEVELOPER and project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only project owner, PM, or admin can manage share links")

    proto = db.query(Prototype).filter(Prototype.project_id == project_id).first()
    if not proto or not proto.screens_spec:
        raise HTTPException(status_code=400, detail="Generate a prototype before sharing it")

    if not proto.share_token:
        proto.share_token = secrets.token_urlsafe(24)
    proto.share_enabled = True
    db.add(proto)
    record_audit_event(
        db,
        action="prototype.share_enabled",
        resource_type="prototype",
        actor=current_user,
        project_id=project_id,
        resource_id=proto.id,
        request=request,
        details={"share_path": f"/share/{proto.share_token}"},
    )
    db.commit()
    db.refresh(proto)
    return {
        "share_enabled": True,
        "share_token": proto.share_token,
        "share_path": f"/share/{proto.share_token}",
    }


@router.delete("/{project_id}/prototype/share", response_model=dict)
def disable_prototype_share(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user),
    request: Request = None,
) -> Any:
    """Revoke and disable the public read-only share link."""
    if current_user.role == UserRole.DEVELOPER and project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only project owner, PM, or admin can revoke share links")

    proto = db.query(Prototype).filter(Prototype.project_id == project_id).first()
    if not proto:
        raise HTTPException(status_code=404, detail="Prototype not found")

    proto.share_enabled = False
    proto.share_token = None
    db.add(proto)
    record_audit_event(
        db,
        action="prototype.share_disabled",
        resource_type="prototype",
        actor=current_user,
        project_id=project_id,
        resource_id=proto.id,
        request=request,
    )
    db.commit()
    return {"share_enabled": False, "share_token": None}

@router.post("/{project_id}/ai/prototype/modify", response_model=dict)
async def modify_prototype(
    project_id: int,
    req: ModificationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    """
    FR-09 & FR-10: Interactive AI Screen Modification via natural language.
    """
    proto = db.query(Prototype).filter(Prototype.project_id == project_id).first()
    if not proto or not proto.screens_spec:
        raise HTTPException(status_code=400, detail="Prototype not yet generated. Please generate prototype first.")

    updated_screens = await ai_service.modify_prototype(proto.screens_spec, req.instruction)
    proto.screens_spec = updated_screens
    proto.current_version = (proto.current_version or 0) + 1
    test_suite = ai_service.verify_prototype_health(updated_screens)

    # Record version with author tracking (FR-13)
    author_name = current_user.full_name or current_user.email or "Project Manager"
    version = PrototypeVersion(
        prototype_id=proto.id,
        version_number=proto.current_version,
        change_summary=f"Modified by {author_name}: '{req.instruction}'",
        screens_snapshot=updated_screens
    )
    db.add(version)

    # Record history (FR-14)
    history = AIInteractionHistory(
        project_id=project_id,
        instruction=req.instruction,
        prompt_type="prototype_modification",
        model_used=ai_service.model_name,
        response_payload={"version": proto.current_version, "telemetry": ai_service.last_usage}
    )
    db.add(history)

    db.commit()
    return {
        "version": proto.current_version,
        "message": f"Successfully updated prototype according to: '{req.instruction}'",
        "screens": updated_screens,
        "test_suite": test_suite
    }


@router.put("/{project_id}/prototype/screens", response_model=dict)
def update_prototype_screens_visually(
    project_id: int,
    payload: VisualScreensUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user),
    request: Request = None,
) -> Any:
    """Persist direct visual editor modifications as a new prototype version snapshot."""
    proto = db.query(Prototype).filter(Prototype.project_id == project_id).first()
    if not proto:
        raise HTTPException(status_code=404, detail="Prototype not found")
    if not isinstance(payload.screens, list) or len(payload.screens) == 0:
        raise HTTPException(status_code=400, detail="Screens payload must be a non-empty list")

    proto.screens_spec = payload.screens
    proto.current_version = (proto.current_version or 0) + 1
    test_suite = ai_service.verify_prototype_health(payload.screens)

    author_name = current_user.full_name or current_user.email or "Project Manager"
    version = PrototypeVersion(
        prototype_id=proto.id,
        version_number=proto.current_version,
        change_summary=f"Visual edit by {author_name}: {payload.summary or 'Updated layout'}",
        screens_snapshot=payload.screens,
    )
    db.add(proto)
    db.add(version)
    record_audit_event(
        db,
        action="prototype.screens_updated",
        resource_type="prototype",
        actor=current_user,
        project_id=project_id,
        resource_id=proto.id,
        request=request,
        details={"version": proto.current_version, "summary": payload.summary},
    )
    db.commit()
    return {
        "version": proto.current_version,
        "screens": payload.screens,
        "test_suite": test_suite,
    }


@router.post("/{project_id}/ai/pipeline/stream")
async def stream_full_pipeline(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user),
):
    """Stream real-time Server-Sent Events (SSE) while executing the full 5-step AI pipeline."""
    req = db.query(Requirement).filter(Requirement.project_id == project_id).first()
    if not req or not req.raw_input:
        raise HTTPException(
            status_code=400,
            detail="Please provide project requirements before running the full pipeline.",
        )

    _enforce_project_token_budget(db, project)

    job = GenerationJob(
        project_id=project_id,
        triggered_by=current_user.id,
        job_type="full_pipeline",
        status="running",
        current_stage="analysis",
        progress_pct=0,
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    async def event_stream():
        def _sse(event_dict: Dict[str, Any]) -> str:
            return f"data: {json.dumps(event_dict)}\n\n"

        def _update_job(stage: str, pct: int, status_val: str = "running", err: Optional[str] = None) -> None:
            job.current_stage = stage
            job.progress_pct = pct
            job.status = status_val
            if err is not None:
                job.error_message = err
            db.add(job)
            db.commit()

        try:
            yield _sse({"step": 1, "total": 5, "job_id": job.id, "stage": "analysis", "status": "running", "message": "Analyzing requirements & architecture..."})
            analysis = await analyze_project_requirements(project_id=project_id, db=db, current_user=current_user, project=project)
            _update_job("analysis", 20)
            yield _sse({"step": 1, "total": 5, "job_id": job.id, "stage": "analysis", "status": "done", "data": analysis})

            yield _sse({"step": 2, "total": 5, "job_id": job.id, "stage": "modules", "status": "running", "message": "Synthesizing core software modules..."})
            modules = await generate_modules(project_id=project_id, db=db, current_user=current_user, project=project)
            _update_job("modules", 40)
            yield _sse({"step": 2, "total": 5, "job_id": job.id, "stage": "modules", "status": "done", "data": modules})

            yield _sse({"step": 3, "total": 5, "job_id": job.id, "stage": "stories", "status": "running", "message": "Generating agile user stories..."})
            stories = await generate_user_stories(project_id=project_id, db=db, current_user=current_user, project=project)
            _update_job("stories", 60)
            yield _sse({"step": 3, "total": 5, "job_id": job.id, "stage": "stories", "status": "done", "data": stories})

            yield _sse({"step": 4, "total": 5, "job_id": job.id, "stage": "database", "status": "running", "message": "Designing relational schema & ERD..."})
            schema = await generate_database_schema(project_id=project_id, db=db, current_user=current_user, project=project)
            _update_job("database", 80)
            yield _sse({"step": 4, "total": 5, "job_id": job.id, "stage": "database", "status": "done", "data": schema})

            yield _sse({"step": 5, "total": 5, "job_id": job.id, "stage": "prototype", "status": "running", "message": "Building interactive UI prototype..."})
            proto = await generate_prototype(project_id=project_id, db=db, current_user=current_user, project=project)
            _update_job("complete", 100, status_val="completed")
            yield _sse({"step": 5, "total": 5, "job_id": job.id, "stage": "prototype", "status": "done", "data": proto})

            yield _sse({"step": 5, "total": 5, "job_id": job.id, "stage": "complete", "status": "complete", "message": "Full 5-step pipeline complete!"})
        except Exception as exc:
            _update_job(job.current_stage or "error", job.progress_pct or 0, status_val="failed", err=str(exc))
            yield _sse({"job_id": job.id, "stage": "error", "status": "error", "message": str(exc)})

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/{project_id}/jobs", response_model=List[GenerationJobOut])
def list_generation_jobs(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user),
) -> Any:
    """Return persistent AI pipeline job execution records for a project."""
    return (
        db.query(GenerationJob)
        .filter(GenerationJob.project_id == project_id)
        .order_by(GenerationJob.created_at.desc(), GenerationJob.id.desc())
        .limit(20)
        .all()
    )

@router.get("/{project_id}/versions", response_model=list)
def get_versions(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    """
    FR-13: Version Management.
    """
    proto = db.query(Prototype).filter(Prototype.project_id == project_id).first()
    if not proto:
        return []
    versions = db.query(PrototypeVersion).filter(PrototypeVersion.prototype_id == proto.id).order_by(PrototypeVersion.version_number.desc()).all()
    
    result = []
    for v in versions:
        summary = v.change_summary or ""
        author = current_user.full_name or current_user.email or "Project Manager"
        if "by " in summary:
            try:
                author_part = summary.split("by ", 1)[1]
                if ":" in author_part:
                    author = author_part.split(":", 1)[0].strip()
                else:
                    author = author_part.strip()
            except Exception:
                pass

        result.append({
            "id": v.id,
            "prototype_id": v.prototype_id,
            "version_number": v.version_number,
            "change_summary": summary,
            "author": author,
            "screens_snapshot": v.screens_snapshot or [],
            "created_at": v.created_at.isoformat() if v.created_at else None
        })
    return result


@router.get("/{project_id}/versions/{version_number}/compare")
def compare_prototype_version(
    project_id: int,
    version_number: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    """Compare the selected prototype version to the previous generation."""
    proto = db.query(Prototype).filter(Prototype.project_id == project_id).first()
    if not proto:
        raise HTTPException(status_code=404, detail="Prototype not found")

    current_version = db.query(PrototypeVersion).filter(
        PrototypeVersion.prototype_id == proto.id,
        PrototypeVersion.version_number == version_number
    ).first()
    if not current_version:
        raise HTTPException(status_code=404, detail="Requested version not found")

    previous_version = db.query(PrototypeVersion).filter(
        PrototypeVersion.prototype_id == proto.id,
        PrototypeVersion.version_number < version_number
    ).order_by(PrototypeVersion.version_number.desc()).first()

    return {
        "current_version": current_version.version_number,
        "current_snapshot": current_version.screens_snapshot,
        "previous_version": previous_version.version_number if previous_version else None,
        "previous_snapshot": previous_version.screens_snapshot if previous_version else None,
        "change_summary": current_version.change_summary,
    }


@router.post("/{project_id}/versions/{version_number}/restore", response_model=dict)
def restore_prototype_version(
    project_id: int,
    version_number: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    """Restore a previous prototype snapshot."""
    proto = db.query(Prototype).filter(Prototype.project_id == project_id).first()
    if not proto:
        raise HTTPException(status_code=404, detail="Prototype not found")

    version = db.query(PrototypeVersion).filter(
        PrototypeVersion.prototype_id == proto.id,
        PrototypeVersion.version_number == version_number
    ).first()
    if not version:
        raise HTTPException(status_code=404, detail="Requested version not found")

    if not isinstance(version.screens_snapshot, list):
        raise HTTPException(status_code=400, detail="Version snapshot is not valid for restore")

    proto.screens_spec = version.screens_snapshot
    proto.current_version = version.version_number
    db.add(proto)
    db.commit()
    db.refresh(proto)

    return {
        "message": "Prototype version restored successfully",
        "version": proto.current_version,
        "screens": proto.screens_spec,
    }


@router.get("/{project_id}/ai/history", response_model=list)
def get_ai_history(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    """
    FR-14: AI Generation History.
    Maintains a recorded history of AI-generated outputs, user instructions,
    generation timestamps, model metadata, and response statuses.
    """
    histories = db.query(AIInteractionHistory).filter(
        AIInteractionHistory.project_id == project_id
    ).order_by(AIInteractionHistory.created_at.desc()).all()

    return [
        {
            "id": h.id,
            "instruction": h.instruction,
            "prompt_type": h.prompt_type,
            "model_used": h.model_used or settings.AI_MODEL_NAME,
            "status": h.status or "success",
            "created_at": h.created_at.isoformat() if h.created_at else None,
            "response_payload": h.response_payload,
        }
        for h in histories
    ]


@router.get("/{project_id}/traceability", response_model=dict)
def get_project_traceability_matrix(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user),
) -> Any:
    """Compute end-to-end traceability coverage from Functional Requirements across modules, stories, tables, and screens."""
    from backend.app.services.ai.senior_engineering import build_traceability_matrix

    req = db.query(Requirement).filter(Requirement.project_id == project_id).first()
    modules = db.query(SoftwareModule).filter(SoftwareModule.project_id == project_id).order_by(SoftwareModule.order_index.asc()).all()
    stories = db.query(UserStory).filter(UserStory.project_id == project_id).order_by(UserStory.id.asc()).all()
    schema = db.query(DatabaseSchema).filter(DatabaseSchema.project_id == project_id).first()
    proto = db.query(Prototype).filter(Prototype.project_id == project_id).first()
    return build_traceability_matrix(req, modules, stories, schema, proto)
