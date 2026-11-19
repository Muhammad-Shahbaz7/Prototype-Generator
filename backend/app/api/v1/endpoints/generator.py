from typing import Any, List, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel

from backend.app.core.database import get_db
from backend.app.models import (
    Project, Requirement, SoftwareModule, UserStory, 
    DatabaseSchema, Prototype, PrototypeVersion, AIInteractionHistory, 
    User, ProjectStatus
)
from backend.app.api.deps import get_current_user, get_project_for_user
from backend.app.services.ai_service import ai_service

router = APIRouter()

class ModificationRequest(BaseModel):
    instruction: str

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
    req.implementation_guide = analysis.get("implementation_guide", {})

    project.status = ProjectStatus.ANALYZING

    # Record interaction history (FR-14)
    history = AIInteractionHistory(
        project_id=project_id,
        instruction="Analyze requirements",
        prompt_type="requirement_analysis",
        model_used=ai_service.model_name,
        response_payload=analysis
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
        response_payload=analysis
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
    current_user: User = Depends(get_current_user)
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
    current_user: User = Depends(get_current_user)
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
    current_user: User = Depends(get_current_user)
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

    db.commit()
    return schema_data

@router.get("/{project_id}/database", response_model=dict)
def get_database_schema(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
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
        return {"screens": [], "version": 0, "test_suite": None}
    screens = proto.screens_spec or []
    if screens and not screens[0].get("theme"):
        latest_version = db.query(PrototypeVersion).filter(
            PrototypeVersion.prototype_id == proto.id
        ).order_by(PrototypeVersion.version_number.desc()).first()
        theme_to_set = "indigo"
        if latest_version and latest_version.change_summary and any(w in latest_version.change_summary.lower() for w in ["theme", "color", "colour", "green", "emerald"]):
            theme_to_set = "emerald"
        for s in screens:
            s["theme"] = theme_to_set
            s["theme_name"] = theme_to_set.capitalize()
        proto.screens_spec = screens
        db.commit()

    # Auto-sync doctors screen if previously requested in version history
    has_doctors_screen = any(s.get("slug") == "doctors" for s in screens)
    if not has_doctors_screen:
        versions = db.query(PrototypeVersion).filter(
            PrototypeVersion.prototype_id == proto.id
        ).all()
        for v in versions:
            if v.change_summary and any(w in v.change_summary.lower() for w in ["doctor", "physician", "doctors"]):
                curr_theme = screens[0].get("theme", "indigo") if screens else "indigo"
                screens.append(ai_service._create_doctors_screen(theme=curr_theme))
                proto.screens_spec = screens
                db.commit()
                break

    test_suite = ai_service.verify_prototype_health(screens)
    return {
        "prototype_id": proto.id,
        "version": proto.current_version,
        "screens": screens,
        "test_suite": test_suite
    }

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
        response_payload={"version": proto.current_version}
    )
    db.add(history)

    db.commit()
    return {
        "version": proto.current_version,
        "message": f"Successfully updated prototype according to: '{req.instruction}'",
        "screens": updated_screens,
        "test_suite": test_suite
    }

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
            "model_used": h.model_used or "Gemini 1.5",
            "status": h.status or "success",
            "created_at": h.created_at.isoformat() if h.created_at else None,
            "response_payload": h.response_payload,
        }
        for h in histories
    ]
