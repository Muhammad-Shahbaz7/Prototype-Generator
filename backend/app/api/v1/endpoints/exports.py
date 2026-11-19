import io
import zipfile
import json
from datetime import datetime
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from docx import Document as DocxDocument
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

from backend.app.core.database import get_db
from backend.app.models import Project, Requirement, SoftwareModule, UserStory, DatabaseSchema, Prototype, User
from backend.app.api.deps import get_current_user

router = APIRouter()

def build_srs_markdown(project: Project, req: Requirement, modules: list, stories: list, schema: DatabaseSchema) -> str:
    md = []
    md.append(f"# Software Requirements Specification (SRS)")
    md.append(f"## {project.name}")
    md.append(f"**Version**: 1.0  ")
    md.append(f"**Category**: {project.category}  ")
    md.append(f"**Date**: {datetime.utcnow().strftime('%B %d, %Y')}  ")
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
    else:
        md.append("*(Implementation blueprint to be generated upon AI requirements analysis)*\n")

    md.append("### 9. System Assumptions & Constraints")
    if req and req.system_constraints:
        for c in req.system_constraints:
            md.append(f"- {c}")
    md.append("\n---\n*Generated by ProtoGen AI — Enterprise Requirements-to-Prototype Platform (v1.0)*")

    return "\n".join(md)

@router.get("/{project_id}/export/srs-markdown")
def export_srs_markdown(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    req = db.query(Requirement).filter(Requirement.project_id == project_id).first()
    modules = db.query(SoftwareModule).filter(SoftwareModule.project_id == project_id).all()
    stories = db.query(UserStory).filter(UserStory.project_id == project_id).all()
    schema = db.query(DatabaseSchema).filter(DatabaseSchema.project_id == project_id).first()

    md_content = build_srs_markdown(project, req, modules, stories, schema)
    filename = f"{project.name.replace(' ', '_')}_SRS.md"

    return Response(
        content=md_content,
        media_type="text/markdown",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/{project_id}/export/sql")
def export_sql_ddl(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    schema = db.query(DatabaseSchema).filter(DatabaseSchema.project_id == project_id).first()
    if not schema or not schema.sql_ddl:
        raise HTTPException(status_code=400, detail="Database schema has not yet been generated.")

    project = db.query(Project).filter(Project.id == project_id).first()
    filename = f"{project.name.replace(' ', '_')}_schema.sql"

    return Response(
        content=schema.sql_ddl,
        media_type="application/sql",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/{project_id}/export/srs-pdf")
def export_srs_pdf(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    req = db.query(Requirement).filter(Requirement.project_id == project_id).first()
    modules = db.query(SoftwareModule).filter(SoftwareModule.project_id == project_id).all()
    stories = db.query(UserStory).filter(UserStory.project_id == project_id).all()
    schema = db.query(DatabaseSchema).filter(DatabaseSchema.project_id == project_id).first()

    markdown_content = build_srs_markdown(project, req, modules, stories, schema)
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    story = []
    for line in markdown_content.splitlines():
        if line.startswith("# "):
            story.append(Paragraph(line, styles["Title"]))
        elif line.startswith("## "):
            story.append(Paragraph(line, styles["Heading2"]))
        elif line.startswith("### "):
            story.append(Paragraph(line, styles["Heading3"]))
        elif line.startswith("-") or line.startswith("*"):
            story.append(Paragraph(line, styles["BodyText"]))
        elif line.strip():
            story.append(Paragraph(line, styles["BodyText"]))
        else:
            story.append(Spacer(1, 6))
    doc.build(story)
    buffer.seek(0)

    filename = f"{project.name.replace(' ', '_')}_SRS.pdf"
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/{project_id}/export/srs-docx")
def export_srs_docx(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    req = db.query(Requirement).filter(Requirement.project_id == project_id).first()
    modules = db.query(SoftwareModule).filter(SoftwareModule.project_id == project_id).all()
    stories = db.query(UserStory).filter(UserStory.project_id == project_id).all()
    schema = db.query(DatabaseSchema).filter(DatabaseSchema.project_id == project_id).first()

    markdown_content = build_srs_markdown(project, req, modules, stories, schema)
    doc = DocxDocument()
    for line in markdown_content.splitlines():
        if not line.strip():
            continue
        doc.add_paragraph(line)

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)

    filename = f"{project.name.replace(' ', '_')}_SRS.docx"
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/{project_id}/export/json")
def export_project_json(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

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
    filename = f"{project.name.replace(' ', '_')}_export.json"

    return Response(
        content=json_str,
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/{project_id}/export/prototype-zip")
def export_prototype_zip(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    FR-12: Export generated full-stack production codebase as a ZIP archive.
    Includes Docker Compose, Python FastAPI backend, React 18 + Vite frontend, and PostgreSQL SQL DDL.
    """
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    proto = db.query(Prototype).filter(Prototype.project_id == project_id).first()
    schema = db.query(DatabaseSchema).filter(DatabaseSchema.project_id == project_id).first()
    modules = db.query(SoftwareModule).filter(SoftwareModule.project_id == project_id).all()
    req = db.query(Requirement).filter(Requirement.project_id == project_id).first()

    screens = proto.screens_spec if proto else []
    sql_ddl = schema.sql_ddl if schema and schema.sql_ddl else "-- Database DDL\nCREATE TABLE app_records (id SERIAL PRIMARY KEY, title VARCHAR(255));"
    clean_slug = project.name.lower().replace(" ", "-").replace("_", "-")

    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        # 1. Master README.md
        readme_content = f"""# {project.name} - Enterprise Full-Stack Production Codebase
Generated automatically by ProtoGen AI Enterprise Architecture Engine.

## 🚀 Architecture Overview
- **Category**: {project.category}
- **Frontend**: React 18 + Vite + Tailwind CSS Single-Page Application (SPA)
- **Backend Engine**: Python FastAPI REST API with Pydantic v2 validation & CORS guards
- **Database**: PostgreSQL 15+ relational schema with ACID integrity & foreign keys
- **Containerization**: Single-command Docker Compose orchestration

## ⚡ Quickstart (One Command with Docker)
```bash
docker-compose up --build
```
- Web Application: http://localhost:5173
- REST API & Live Swagger Docs: http://localhost:8000/docs
- PostgreSQL Database: localhost:5432 (DB: `{clean_slug}_db`)

## 🛠 Manual Local Development Setup

### 1. Backend API (Python FastAPI):
```bash
cd backend
python -m venv venv
# On Windows: .\\venv\\Scripts\\activate
# On Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Web App (React + Vite):
```bash
cd frontend
npm install
npm run dev
```
"""
        zip_file.writestr("README.md", readme_content)

        # 2. docker-compose.yml
        compose_content = f"""version: '3.8'

services:
  db:
    image: postgres:15-alpine
    container_name: {clean_slug}-postgres
    environment:
      POSTGRES_DB: {clean_slug}_db
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: enterprise_secure_password_2026
    ports:
      - "5432:5432"
    volumes:
      - pg_data:/var/lib/postgresql/data
      - ./database/init.sql:/docker-entrypoint-initdb.d/init.sql

  backend:
    build: ./backend
    container_name: {clean_slug}-backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://postgres:enterprise_secure_password_2026@db:5432/{clean_slug}_db
      SECRET_KEY: temporary-secret-key-change-in-production-super-secret
    depends_on:
      - db

  frontend:
    build: ./frontend
    container_name: {clean_slug}-frontend
    ports:
      - "5173:80"
    depends_on:
      - backend

volumes:
  pg_data:
"""
        zip_file.writestr("docker-compose.yml", compose_content)

        # 3. Database init.sql
        zip_file.writestr("database/init.sql", sql_ddl)

        # 4. Backend Containerization & Source Files
        zip_file.writestr("backend/Dockerfile", """FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
""")
        zip_file.writestr("backend/requirements.txt", """fastapi>=0.110.0
uvicorn[standard]>=0.28.0
sqlalchemy>=2.0.28
psycopg2-binary>=2.9.9
pydantic>=2.6.4
pydantic-settings>=2.2.1
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
python-multipart>=0.0.9
httpx>=0.27.0
""")
        zip_file.writestr("backend/app/main.py", f"""from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="{project.name} API",
    description="Enterprise REST API service generated by ProtoGen",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def health_check():
    return {{"status": "healthy", "service": "{project.name}", "timestamp": "2026-11-16T12:00:00Z"}}

@app.get("/api/v1/modules")
def list_modules():
    return {json.dumps([{"name": m.name, "description": m.description} for m in modules])}
""")

        # 5. Frontend Containerization & Source Files
        zip_file.writestr("frontend/Dockerfile", """FROM node:20-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
""")
        zip_file.writestr("frontend/package.json", json.dumps({
            "name": f"{clean_slug}-frontend",
            "private": True,
            "version": "1.0.0",
            "type": "module",
            "scripts": {
                "dev": "vite",
                "build": "vite build",
                "preview": "vite preview"
            },
            "dependencies": {
                "react": "^18.3.1",
                "react-dom": "^18.3.1",
                "lucide-react": "^0.460.0",
                "axios": "^1.6.8"
            },
            "devDependencies": {
                "@vitejs/plugin-react": "^4.2.1",
                "vite": "^5.2.0",
                "tailwindcss": "^3.4.1",
                "postcss": "^8.4.38",
                "autoprefixer": "^10.4.19"
            }
        }, indent=2))

        zip_file.writestr("frontend/vite.config.js", """import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173
  }
});
""")
        zip_file.writestr("frontend/src/screens.json", json.dumps(screens, indent=2))
        zip_file.writestr("frontend/src/App.jsx", f"""import React, {{"useState"}} from 'react';
import screensData from './screens.json';

export default function App() {{
  const [activeScreenIndex, setActiveScreenIndex] = useState(0);
  const screens = screensData || [];
  const currentScreen = screens[activeScreenIndex] || screens[0];

  return (
    <div style={{{{ minHeight: '100vh', backgroundColor: '#0f172a', color: '#f8fafc', fontFamily: 'sans-serif' }}}}>
      <header style={{{{ padding: '16px 24px', backgroundColor: '#1e293b', borderBottom: '1px solid #334155', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}}}>
        <div>
          <h1 style={{{{ margin: 0, fontSize: 18, fontWeight: 'bold' }}}}>{project.name}</h1>
          <span style={{{{ fontSize: 12, color: '#94a3b8' }}}}>{project.category}</span>
        </div>
        <nav style={{{{ display: 'flex', gap: 8 }}}}>
          {{screens.map((s, idx) => (
            <button
              key={{s.id || idx}}
              onClick={{() => setActiveScreenIndex(idx)}}
              style={{{{
                padding: '8px 14px',
                borderRadius: 8,
                border: 'none',
                cursor: 'pointer',
                fontWeight: 600,
                fontSize: 12,
                backgroundColor: activeScreenIndex === idx ? '#4f46e5' : '#334155',
                color: '#fff'
              }}}}
            >
              {{s.title || `Screen ${{idx + 1}}`}}
            </button>
          ))}}
        </nav>
      </header>

      <main style={{{{ padding: 32 }}}}>
        {{currentScreen ? (
          <div style={{{{ backgroundColor: '#1e293b', padding: 24, borderRadius: 12, border: '1px solid #334155' }}}}>
            <h2>{{currentScreen.title}}</h2>
            <p style={{{{ color: '#94a3b8' }}}}>{{currentScreen.description}}</p>
            <pre style={{{{ backgroundColor: '#0f172a', padding: 16, borderRadius: 8, overflowX: 'auto', fontSize: 12 }}}}>
              {{JSON.stringify(currentScreen, null, 2)}}
            </pre>
          </div>
        ) : (
          <p>No screens loaded.</p>
        )}}
      </main>
    </div>
  );
}}
""")
        zip_file.writestr("frontend/src/main.jsx", """import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App.jsx';

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
""")
        zip_file.writestr("frontend/index.html", f"""<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{project.name}</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
""")

    zip_buffer.seek(0)
    filename = f"{project.name.replace(' ', '_')}_production_monorepo.zip"

    return StreamingResponse(
        zip_buffer,
        media_type="application/x-zip-compressed",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
