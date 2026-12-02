import io
import re
import json
from datetime import datetime, timezone
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.core.database import get_db
from backend.app.models import Project, Requirement, SoftwareModule, UserStory, DatabaseSchema, Prototype, User
from backend.app.api.deps import get_current_user, get_project_for_user
from backend.app.services.export_builders import (
    build_openapi_spec,
    build_starter_monorepo_zip,
    build_stories_csv,
    render_srs_docx,
    render_srs_pdf,
)

router = APIRouter()


def _safe_filename(name: str, suffix: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", (name or "project").strip()).strip("_") or "project"
    return f"{cleaned}_{suffix}"

def build_srs_markdown(project: Project, req: Requirement, modules: list, stories: list, schema: DatabaseSchema) -> str:
    md = []
    md.append(f"# Software Requirements Specification (SRS)")
    md.append(f"## {project.name}")
    md.append(f"**Version**: 1.0  ")
    md.append(f"**Category**: {project.category}  ")
    md.append(f"**Date**: {datetime.now(timezone.utc).strftime('%B %d, %Y')}  ")
    md.append(f"**Author / Lead**: {project.owner.full_name or project.owner.email if project.owner else 'Project Lead'}\n")
    md.append("---\n")

    md.append("### 1. Project Overview & Business Objectives")
    md.append(f"**Description**: {project.description or 'No overview description provided.'}\n")
    if req:
        if req.problem_statement:
            md.append(f"**Business Problem Statement**:\n{req.problem_statement}\n")
        if req.target_audience:
            md.append(f"**Target Audience**:\n{req.target_audience}\n")

    md.append("### 2. User Roles & Personas")
    if req and req.user_roles_identified:
        for r in req.user_roles_identified:
            md.append(f"- **{r.get('role', 'Role')}**: {r.get('description', '')}")
    else:
        md.append("- Administrator\n- Project Manager\n- End User")
    md.append("\n")

    md.append("### 3. Functional Requirements")
    if req and req.functional_requirements:
        for fr in req.functional_requirements:
            md.append(f"- **{fr.get('id', 'FR')}**: {fr.get('title', '')} — {fr.get('description', '')}")
    else:
        md.append("*(Requirements to be generated through AI analysis)*")
    md.append("\n")

    md.append("### 4. Non-Functional Requirements")
    if req and req.non_functional_requirements:
        for nfr in req.non_functional_requirements:
            md.append(f"- **{nfr.get('id', 'NFR')}** [{nfr.get('category', 'Quality')}]: {nfr.get('description', '')}")
    else:
        md.append("- Target response latency < 300ms\n- AES-256 data encryption at rest")
    md.append("\n")

    md.append("### 5. System Software Modules")
    if modules:
        for m in modules:
            md.append(f"#### Module: {m.name}")
            md.append(f"{m.description or ''}\n")
            if m.key_features:
                md.append("**Key Features**:")
                for f in m.key_features:
                    md.append(f"  * {f}")
            if m.inputs:
                md.append(f"**Inputs**: {', '.join(m.inputs)}")
            if m.outputs:
                md.append(f"**Outputs**: {', '.join(m.outputs)}")
            md.append("\n")
    else:
        md.append("*(No modules configured yet)*\n")

    md.append("### 6. User Stories & Acceptance Criteria")
    if stories:
        for s in stories:
            md.append(f"#### Story: {s.title} ({s.priority} Priority)")
            md.append(f"> As a **{s.user_role}**, I want to **{s.action}**, so that **{s.benefit}**.\n")
            if s.acceptance_criteria:
                md.append("**Acceptance Criteria**:")
                for ac in s.acceptance_criteria:
                    md.append(f"- [ ] {ac}")
            md.append("\n")
    else:
        md.append("*(No user stories recorded)*\n")

    md.append("### 7. Relational Database Architecture & ERD")
    if schema and getattr(schema, "tables_spec", None):
        md.append("| Table | Columns | Description |")
        md.append("|---|---|---|")
        for tbl in schema.tables_spec:
            cols = ", ".join(
                f"{c.get('name', '')} ({c.get('type', 'TEXT')})"
                for c in (tbl.get("columns") or [])[:6]
                if isinstance(c, dict)
            )
            md.append(
                f"| {str(tbl.get('name', 'table')).replace('|', '/')} "
                f"| {cols.replace('|', '/')} "
                f"| {str(tbl.get('description', '') or 'Entity table').replace('|', '/')} |"
            )
        md.append("")
    if schema and schema.mermaid_erd:
        md.append("```mermaid")
        md.append(schema.mermaid_erd)
        md.append("```\n")
    if schema and schema.sql_ddl:
        md.append("```sql")
        md.append(schema.sql_ddl)
        md.append("```\n")

    md.append("### 8. Principal Engineer Implementation Blueprint & Beginner Roadmap")
    guide = getattr(req, "implementation_guide", None) or {}
    if guide:
        if guide.get("architecture_overview"):
            md.append(f"**Architecture Overview**:\n{guide.get('architecture_overview')}\n")
        
        stack = guide.get("recommended_tech_stack", [])
        if stack:
            md.append("#### Recommended Production Tech Stack (Beginner-Friendly)")
            for item in stack:
                md.append(f"- **{item.get('component', '')}**: `{item.get('recommended_tech', '')}`")
                md.append(f"  * *Why*: {item.get('beginner_reason', '')}")
            md.append("\n")

        if guide.get("project_folder_structure"):
            md.append("#### Project Directory & File Structure")
            md.append("```text")
            md.append(guide.get("project_folder_structure"))
            md.append("```\n")

        roadmap = guide.get("step_by_step_roadmap", [])
        if roadmap:
            md.append("#### Step-by-Step Implementation Roadmap for Beginners")
            for phase in roadmap:
                md.append(f"##### {phase.get('phase_name', '')}")
                md.append(f"**Goal**: {phase.get('goal', '')}\n")
                md.append(f"**Instructions**: {phase.get('beginner_instructions', '')}\n")
                cmds = phase.get("terminal_commands", [])
                if cmds:
                    md.append("**Terminal Commands**:")
                    md.append("```bash")
                    for c in cmds:
                        md.append(c)
                    md.append("```")
                files = phase.get("key_files_to_create", [])
                if files:
                    md.append(f"**Key Files**: `{', '.join(files)}`\n")

        global_ready = guide.get("global_readiness", {})
        if global_ready:
            md.append("#### Global Scale, Regional Payments & Legal Compliance")
            md.append(f"- **Target Region**: {global_ready.get('region', 'Global')}")
            md.append(f"- **Localization & Currency**: {global_ready.get('localization', '')}")
            md.append(f"- **Regional Payment Gateways**: {global_ready.get('regional_payment_gateways', '')}")
            md.append(f"- **Compliance Standards**: {global_ready.get('compliance_and_security', '')}\n")

        pitfalls = guide.get("beginner_pitfalls_to_avoid", [])
        if pitfalls:
            md.append("#### Beginner Pitfalls to Avoid")
            for p in pitfalls:
                md.append(f"- {p}")
            md.append("\n")

        senior = guide.get("senior_engineering", {})
        if senior:
            md.append("#### Senior Architect Records (ADR, STRIDE & Capacity)")
            for adr in senior.get("adrs", []):
                md.append(f"- **{adr.get('id', 'ADR')}: {adr.get('title', '')}** ({adr.get('status', 'Accepted')}) — {adr.get('decision', '')}")
            if senior.get("threat_model"):
                md.append("\n| STRIDE Category | Threat | Mitigation | Severity |")
                md.append("|---|---|---|---|")
                for tm in senior["threat_model"]:
                    md.append(
                        f"| {tm.get('stride', '')} | {tm.get('threat', '').replace('|', '/')} "
                        f"| {tm.get('mitigation', '').replace('|', '/')} | {tm.get('severity', '')} |"
                    )
                md.append("")
            comp = senior.get("enterprise_compliance", {})
            if comp.get("controls"):
                md.append("**Regulatory & Cloud Residency Controls**:")
                for ctrl in comp["controls"]:
                    md.append(f"- {ctrl}")
                md.append("")
    else:
        md.append("*(Implementation blueprint to be generated upon AI requirements analysis)*\n")

    md.append("### 9. System Assumptions & Constraints")
    if req and req.system_constraints:
        for c in req.system_constraints:
            md.append(f"- {c}")
    md.append(f"\n---\n*Generated by {settings.BRAND_NAME} — {settings.BRAND_TAGLINE}*")

    return "\n".join(md)

@router.get("/{project_id}/export/srs-markdown")
def export_srs_markdown(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
):
    req = db.query(Requirement).filter(Requirement.project_id == project_id).first()
    modules = db.query(SoftwareModule).filter(SoftwareModule.project_id == project_id).all()
    stories = db.query(UserStory).filter(UserStory.project_id == project_id).all()
    schema = db.query(DatabaseSchema).filter(DatabaseSchema.project_id == project_id).first()

    md_content = build_srs_markdown(project, req, modules, stories, schema)
    filename = _safe_filename(project.name, "SRS.md")

    return Response(
        content=md_content,
        media_type="text/markdown",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/{project_id}/export/sql")
def export_sql_ddl(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
):
    schema = db.query(DatabaseSchema).filter(DatabaseSchema.project_id == project_id).first()
    if not schema or not schema.sql_ddl:
        raise HTTPException(status_code=400, detail="Database schema has not yet been generated.")

    filename = _safe_filename(project.name, "schema.sql")

    return Response(
        content=schema.sql_ddl,
        media_type="application/sql",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/{project_id}/export/srs-pdf")
def export_srs_pdf(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
):
    req = db.query(Requirement).filter(Requirement.project_id == project_id).first()
    modules = db.query(SoftwareModule).filter(SoftwareModule.project_id == project_id).all()
    stories = db.query(UserStory).filter(UserStory.project_id == project_id).all()
    schema = db.query(DatabaseSchema).filter(DatabaseSchema.project_id == project_id).first()

    markdown_content = build_srs_markdown(project, req, modules, stories, schema)
    pdf_bytes = render_srs_pdf(markdown_content)

    filename = _safe_filename(project.name, "SRS.pdf")
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/{project_id}/export/srs-docx")
def export_srs_docx(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
):
    req = db.query(Requirement).filter(Requirement.project_id == project_id).first()
    modules = db.query(SoftwareModule).filter(SoftwareModule.project_id == project_id).all()
    stories = db.query(UserStory).filter(UserStory.project_id == project_id).all()
    schema = db.query(DatabaseSchema).filter(DatabaseSchema.project_id == project_id).first()

    markdown_content = build_srs_markdown(project, req, modules, stories, schema)
    docx_bytes = render_srs_docx(markdown_content)

    filename = _safe_filename(project.name, "SRS.docx")
    return StreamingResponse(
        io.BytesIO(docx_bytes),
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/{project_id}/export/json")
def export_project_json(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
):
    req = db.query(Requirement).filter(Requirement.project_id == project_id).first()
    modules = db.query(SoftwareModule).filter(SoftwareModule.project_id == project_id).all()
    stories = db.query(UserStory).filter(UserStory.project_id == project_id).all()
    schema = db.query(DatabaseSchema).filter(DatabaseSchema.project_id == project_id).first()
    proto = db.query(Prototype).filter(Prototype.project_id == project_id).first()

    data = {
        "project": {
            "name": project.name,
            "description": project.description,
            "category": project.category,
            "status": project.status.value,
            "created_at": str(project.created_at)
        },
        "requirements": {
            "user_roles": req.user_roles_identified if req else [],
            "functional_requirements": req.functional_requirements if req else [],
            "non_functional_requirements": req.non_functional_requirements if req else [],
            "business_rules": req.business_rules if req else [],
            "system_constraints": req.system_constraints if req else [],
            "clarifications": req.clarification_questions if req else []
        },
        "modules": [{"name": m.name, "description": m.description, "features": m.key_features} for m in modules],
        "user_stories": [{"title": s.title, "role": s.user_role, "action": s.action, "benefit": s.benefit, "criteria": s.acceptance_criteria} for s in stories],
        "database": {
            "tables": schema.tables_spec if schema else [],
            "sql": schema.sql_ddl if schema else ""
        },
        "prototype": {
            "screens": proto.screens_spec if proto else [],
            "version": proto.current_version if proto else 0
        }
    }

    json_str = json.dumps(data, indent=2)
    filename = _safe_filename(project.name, "export.json")

    return Response(
        content=json_str,
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/{project_id}/export/prototype-zip")
def export_prototype_zip(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user)
):
    """
    FR-12: Export generated full-stack production codebase as a ZIP archive.
    Includes Docker Compose, Python FastAPI backend, React 18 + Vite frontend, and PostgreSQL SQL DDL.
    """

    proto = db.query(Prototype).filter(Prototype.project_id == project_id).first()
    schema = db.query(DatabaseSchema).filter(DatabaseSchema.project_id == project_id).first()
    modules = db.query(SoftwareModule).filter(SoftwareModule.project_id == project_id).all()

    zip_bytes = build_starter_monorepo_zip(project, proto, schema, modules)
    filename = _safe_filename(project.name, "production_monorepo.zip")

    return StreamingResponse(
        io.BytesIO(zip_bytes),
        media_type="application/x-zip-compressed",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@router.get("/{project_id}/export/stories-csv")
def export_stories_csv(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user),
):
    """Export project user stories as a Jira/Linear-ready CSV backlog file."""
    stories = db.query(UserStory).filter(UserStory.project_id == project_id).order_by(UserStory.id.asc()).all()
    csv_content = build_stories_csv(project, stories)
    filename = _safe_filename(project.name, "user_stories_jira.csv")
    return Response(
        content=csv_content,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/{project_id}/export/openapi")
def export_openapi_spec(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project: Project = Depends(get_project_for_user),
):
    """Export an OpenAPI 3.1.0 specification generated from project schema and modules."""
    schema = db.query(DatabaseSchema).filter(DatabaseSchema.project_id == project_id).first()
    modules = db.query(SoftwareModule).filter(SoftwareModule.project_id == project_id).all()
    spec = build_openapi_spec(project, schema, modules)
    filename = _safe_filename(project.name, "openapi.json")
    return Response(
        content=json.dumps(spec, indent=2),
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
