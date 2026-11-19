from typing import Any, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from pydantic import BaseModel

from backend.app.core.database import get_db
from backend.app.models import Project, Requirement, User
from backend.app.api.deps import get_current_user, get_project_for_user
from backend.app.services.document_parser import extract_text_from_file

router = APIRouter()

class RequirementsInput(BaseModel):
    raw_input: str
    problem_statement: Optional[str] = None
    target_audience: Optional[str] = None

@router.get("/{project_id}", response_model=dict)
def get_requirements(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    req = db.query(Requirement).filter(Requirement.project_id == project_id).first()
    if not req:
        return {"project_id": project_id, "raw_input": "", "status": "empty"}

    return {
        "project_id": project_id,
        "raw_input": req.raw_input,
        "problem_statement": req.problem_statement,
        "target_audience": req.target_audience,
        "project_purpose": req.project_purpose,
        "business_objectives": req.business_objectives or [],
        "user_roles_identified": req.user_roles_identified or [],
        "functional_requirements": req.functional_requirements or [],
        "non_functional_requirements": req.non_functional_requirements or [],
        "business_rules": req.business_rules or [],
        "system_constraints": req.system_constraints or [],
        "clarification_questions": req.clarification_questions or [],
        "implementation_guide": getattr(req, "implementation_guide", {}) or {},
        "created_at": req.created_at,
        "updated_at": req.updated_at
    }

@router.post("/{project_id}", response_model=dict)
def save_requirements(
    project_id: int,
    data: RequirementsInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    req = db.query(Requirement).filter(Requirement.project_id == project_id).first()
    if not req:
        req = Requirement(
            project_id=project_id,
            raw_input=data.raw_input,
            problem_statement=data.problem_statement,
            target_audience=data.target_audience
        )
        db.add(req)
    else:
        req.raw_input = data.raw_input
        req.problem_statement = data.problem_statement
        req.target_audience = data.target_audience

    db.commit()
    db.refresh(req)
    return {"message": "Requirements saved successfully", "project_id": project_id}

@router.post("/{project_id}/upload-document", response_model=dict)
async def upload_document(
    project_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
) -> Any:
    """
    FR-03: Upload supporting requirement documents (PDF/DOCX/TXT) and parse text.
    """
    allowed_extensions = {".pdf", ".doc", ".docx", ".txt", ".md"}
    if not file.filename:
        raise HTTPException(status_code=400, detail="File name is required.")

    file_ext = "." + file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {file_ext or 'unknown'}. Allowed types: {sorted(allowed_extensions)}"
        )

    content = await file.read()
    max_bytes = 5 * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=400,
            detail=f"File is too large. Maximum allowed size is {max_bytes // (1024 * 1024)}MB."
        )

    extracted_text = extract_text_from_file(file.filename, content)

    req = db.query(Requirement).filter(Requirement.project_id == project_id).first()
    if not req:
        req = Requirement(
            project_id=project_id,
            raw_input=extracted_text,
            problem_statement=f"Imported from {file.filename}"
        )
        db.add(req)
    else:
        if req.raw_input:
            req.raw_input += f"\n\n--- Document: {file.filename} ---\n" + extracted_text
        else:
            req.raw_input = extracted_text

    db.commit()
    return {
        "filename": file.filename,
        "size": len(content),
        "extracted_preview": extracted_text[:300] + "..." if len(extracted_text) > 300 else extracted_text,
        "message": f"Successfully parsed {file.filename} into project requirements."
    }
