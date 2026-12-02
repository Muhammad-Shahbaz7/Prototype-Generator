import csv
import io
import json
import re
from xml.sax.saxutils import escape
import zipfile
from docx import Document as DocxDocument
from docx.shared import Pt
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import HRFlowable, Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle

from backend.app.core.config import settings


_MD_TABLE_SEP_RE = re.compile(r"^\|?[\s:-]+(\|[\s:-]+)+\|?$")


def _parse_markdown_table(table_lines: list[str]) -> list[list[str]]:
    rows: list[list[str]] = []
    for raw in table_lines:
        stripped = raw.strip()
        if _MD_TABLE_SEP_RE.match(stripped):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if cells:
            rows.append(cells)
    if not rows:
        return []
    max_cols = max(len(r) for r in rows)
    return [r + [""] * (max_cols - len(r)) for r in rows]


def _format_inline_reportlab(text: str) -> str:
    escaped = escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escaped)
    escaped = re.sub(r"`([^`]+)`", r"<font face='Courier'>\1</font>", escaped)
    return escaped


def render_srs_pdf(markdown_content: str) -> bytes:
    """Render SRS markdown into a formatted, XML-safe PDF document."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40,
    )
    styles = getSampleStyleSheet()
    code_style = ParagraphStyle(
        "CodeBlock",
        parent=styles["Code"],
        fontName="Courier",
        fontSize=8,
        leading=11,
        backColor=colors.HexColor("#f1f5f9"),
        borderPadding=6,
        leftIndent=8,
        rightIndent=8,
    )
    quote_style = ParagraphStyle(
        "QuoteBlock",
        parent=styles["BodyText"],
        leftIndent=14,
        textColor=colors.HexColor("#334155"),
    )

    story = []
    in_code_block = False
    code_lines = []
    table_lines = []

    def _flush_pdf_table():
        nonlocal table_lines
        if not table_lines:
            return
        parsed = _parse_markdown_table(table_lines)
        table_lines = []
        if not parsed:
            return
        cell_style = ParagraphStyle("TableCell", parent=styles["BodyText"], fontSize=8.5, leading=11)
        header_style = ParagraphStyle(
            "TableHeader",
            parent=styles["BodyText"],
            fontSize=8.5,
            leading=11,
            textColor=colors.white,
        )
        data = []
        for idx, row in enumerate(parsed):
            st = header_style if idx == 0 else cell_style
            data.append([Paragraph(f"<b>{_format_inline_reportlab(c)}</b>" if idx == 0 else _format_inline_reportlab(c), st) for c in row])
        tbl = Table(data, repeatRows=1)
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(tbl)
        story.append(Spacer(1, 8))

    for raw_line in markdown_content.splitlines():
        stripped = raw_line.strip()

        if stripped.startswith("```"):
            _flush_pdf_table()
            if in_code_block:
                story.append(Preformatted("\n".join(code_lines), code_style))
                story.append(Spacer(1, 6))
                code_lines = []
                in_code_block = False
            else:
                in_code_block = True
            continue

        if in_code_block:
            code_lines.append(raw_line)
            continue

        if stripped.startswith("|") and stripped.endswith("|") and stripped.count("|") >= 2:
            table_lines.append(stripped)
            continue

        _flush_pdf_table()

        if not stripped:
            story.append(Spacer(1, 5))
        elif stripped == "---":
            story.append(Spacer(1, 4))
            story.append(HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#cbd5e1")))
            story.append(Spacer(1, 6))
        elif stripped.startswith("# "):
            story.append(Paragraph(_format_inline_reportlab(stripped[2:]), styles["Title"]))
        elif stripped.startswith("## "):
            story.append(Paragraph(_format_inline_reportlab(stripped[3:]), styles["Heading2"]))
        elif stripped.startswith("### "):
            story.append(Paragraph(_format_inline_reportlab(stripped[4:]), styles["Heading3"]))
        elif stripped.startswith("#### ") or stripped.startswith("##### "):
            heading_text = stripped.lstrip("#").strip()
            story.append(Paragraph(f"<b>{_format_inline_reportlab(heading_text)}</b>", styles["Heading4"]))
        elif stripped.startswith("> "):
            story.append(Paragraph(_format_inline_reportlab(stripped[2:]), quote_style))
        elif stripped.startswith("- [ ] "):
            story.append(Paragraph(f"&#9744; {_format_inline_reportlab(stripped[6:])}", styles["BodyText"]))
        elif stripped.startswith("- ") or stripped.startswith("* "):
            story.append(Paragraph(f"&bull; {_format_inline_reportlab(stripped[2:])}", styles["BodyText"]))
        else:
            story.append(Paragraph(_format_inline_reportlab(stripped), styles["BodyText"]))

    _flush_pdf_table()
    if code_lines:
        story.append(Preformatted("\n".join(code_lines), code_style))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def _add_formatted_runs(paragraph, text: str) -> None:
    parts = re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Courier New"
            run.font.size = Pt(9.5)
        else:
            paragraph.add_run(part)


def render_srs_docx(markdown_content: str) -> bytes:
    """Render SRS markdown into a structured Word (.docx) document."""
    doc = DocxDocument()
    in_code_block = False
    code_lines = []
    table_lines = []

    def _flush_docx_table():
        nonlocal table_lines
        if not table_lines:
            return
        parsed = _parse_markdown_table(table_lines)
        table_lines = []
        if not parsed:
            return
        tbl = doc.add_table(rows=len(parsed), cols=len(parsed[0]))
        tbl.style = "Table Grid"
        for r_idx, row in enumerate(parsed):
            for c_idx, val in enumerate(row):
                cell = tbl.rows[r_idx].cells[c_idx]
                cell.text = ""
                p = cell.paragraphs[0]
                run = p.add_run(val)
                if r_idx == 0:
                    run.bold = True

    for raw_line in markdown_content.splitlines():
        stripped = raw_line.strip()

        if stripped.startswith("```"):
            _flush_docx_table()
            if in_code_block:
                p = doc.add_paragraph()
                run = p.add_run("\n".join(code_lines))
                run.font.name = "Courier New"
                run.font.size = Pt(9)
                code_lines = []
                in_code_block = False
            else:
                in_code_block = True
            continue

        if in_code_block:
            code_lines.append(raw_line)
            continue

        if stripped.startswith("|") and stripped.endswith("|") and stripped.count("|") >= 2:
            table_lines.append(stripped)
            continue

        _flush_docx_table()

        if not stripped or stripped == "---":
            continue
        if stripped.startswith("# "):
            doc.add_heading(stripped[2:], level=0)
        elif stripped.startswith("## "):
            doc.add_heading(stripped[3:], level=1)
        elif stripped.startswith("### "):
            doc.add_heading(stripped[4:], level=2)
        elif stripped.startswith("#### ") or stripped.startswith("##### "):
            doc.add_heading(stripped.lstrip("#").strip(), level=3)
        elif stripped.startswith("- [ ] "):
            p = doc.add_paragraph(style="List Bullet")
            _add_formatted_runs(p, f"[ ] {stripped[6:]}")
        elif stripped.startswith("- ") or stripped.startswith("* "):
            p = doc.add_paragraph(style="List Bullet")
            _add_formatted_runs(p, stripped[2:])
        elif stripped.startswith("> "):
            p = doc.add_paragraph()
            _add_formatted_runs(p, stripped[2:])
        else:
            p = doc.add_paragraph()
            _add_formatted_runs(p, stripped)

    _flush_docx_table()
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()


def build_stories_csv(project, stories: list) -> str:
    """Build a Jira/Linear-compatible CSV backlog export from user stories."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Issue Key",
        "Summary",
        "Issue Type",
        "Priority",
        "Role",
        "Description",
        "Acceptance Criteria",
        "Project",
    ])
    prefix = re.sub(r"[^A-Z0-9]+", "", (project.name or "PROJ").upper())[:5] or "PROJ"
    for idx, s in enumerate(stories, start=1):
        criteria = " | ".join(s.acceptance_criteria or []) if isinstance(s.acceptance_criteria, list) else str(s.acceptance_criteria or "")
        desc = f"As a {s.user_role}, I want to {s.action}, so that {s.benefit}."
        writer.writerow([
            f"{prefix}-{idx}",
            s.title or f"Story {idx}",
            "Story",
            s.priority or "Medium",
            s.user_role or "User",
            desc,
            criteria,
            project.name,
        ])
    return output.getvalue()


def _sanitize_ident(name: str, fallback: str = "records") -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_]+", "_", (name or fallback).strip().lower()).strip("_")
    if not cleaned or cleaned[0].isdigit():
        cleaned = f"t_{cleaned}" if cleaned else fallback
    return cleaned


def _sql_type_to_sqlalchemy(col_type: str) -> str:
    t = (col_type or "").upper()
    if any(k in t for k in ["INT", "SERIAL"]):
        return "Integer"
    if any(k in t for k in ["BOOL"]):
        return "Boolean"
    if any(k in t for k in ["FLOAT", "DOUBLE", "NUMERIC", "DECIMAL"]):
        return "Float"
    if "TEXT" in t:
        return "Text"
    if any(k in t for k in ["DATE", "TIME"]):
        return "DateTime"
    return "String(255)"


def _build_generated_models_py(tables: list, modules: list) -> tuple[str, list]:
    normalized_tables = []
    if tables:
        for idx, t in enumerate(tables):
            tbl_name = _sanitize_ident(t.get("name", ""), f"entity_{idx}")
            cols = t.get("columns") or []
            col_defs = []
            for c in cols:
                if isinstance(c, dict):
                    c_name = _sanitize_ident(c.get("name", ""), "field")
                    if c_name == "id":
                        continue
                    col_defs.append((c_name, _sql_type_to_sqlalchemy(c.get("type", "VARCHAR"))))
                elif isinstance(c, str):
                    c_name = _sanitize_ident(c.split()[0], "field")
                    if c_name == "id":
                        continue
                    col_defs.append((c_name, "String(255)"))
            if not col_defs:
                col_defs = [("name", "String(255)"), ("status", "String(100)")]
            normalized_tables.append((tbl_name, col_defs))
    else:
        base_entities = [_sanitize_ident(m.name, f"module_{i}") for i, m in enumerate(modules or [])] or ["items"]
        for ent in base_entities:
            normalized_tables.append((ent, [("name", "String(255)"), ("description", "Text"), ("status", "String(100)")]))

    lines = [
        "from datetime import datetime, timezone",
        "from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text",
        "from app.database import Base",
        "",
    ]
    registry_entries = []
    for tbl_name, col_defs in normalized_tables:
        class_name = "".join(part.capitalize() for part in tbl_name.split("_")) + "Model"
        lines.append(f"class {class_name}(Base):")
        lines.append(f'    __tablename__ = "{tbl_name}"')
        lines.append("    id = Column(Integer, primary_key=True, index=True)")
        for c_name, sa_type in col_defs:
            lines.append(f"    {c_name} = Column({sa_type}, nullable=True)")
        lines.append("    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))")
        lines.append("")
        registry_entries.append((tbl_name, class_name, [c[0] for c in col_defs]))

    lines.append("MODEL_REGISTRY = {")
    for tbl_name, class_name, _ in registry_entries:
        lines.append(f'    "{tbl_name}": {class_name},')
    lines.append("}")
    lines.append("")
    return "\n".join(lines), registry_entries


def _build_generated_routes_py(tables: list, modules: list) -> tuple[str, str]:
    models_py, registry_entries = _build_generated_models_py(tables, modules)
    routes_py = '''from typing import Any, Dict, List
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import MODEL_REGISTRY

router = APIRouter()


class RecordCreate(BaseModel):
    payload: Dict[str, Any]


def _serialize(obj: Any) -> Dict[str, Any]:
    return {col.name: getattr(obj, col.name) for col in obj.__table__.columns}


@router.get("/entities")
def list_entities() -> Dict[str, List[str]]:
    return {"entities": list(MODEL_REGISTRY.keys())}


@router.get("/{entity}")
def list_records(entity: str, db: Session = Depends(get_db)) -> List[Dict[str, Any]]:
    model_cls = MODEL_REGISTRY.get(entity)
    if not model_cls:
        raise HTTPException(status_code=404, detail=f"Unknown entity '{entity}'")
    rows = db.query(model_cls).order_by(model_cls.id.desc()).all()
    return [_serialize(r) for r in rows]


@router.post("/{entity}", status_code=201)
def create_record(entity: str, body: RecordCreate, db: Session = Depends(get_db)) -> Dict[str, Any]:
    model_cls = MODEL_REGISTRY.get(entity)
    if not model_cls:
        raise HTTPException(status_code=404, detail=f"Unknown entity '{entity}'")
    valid_cols = {col.name for col in model_cls.__table__.columns if col.name not in {"id", "created_at"}}
    filtered_data = {k: v for k, v in body.payload.items() if k in valid_cols}
    instance = model_cls(**filtered_data)
    db.add(instance)
    db.commit()
    db.refresh(instance)
    return _serialize(instance)


@router.delete("/{entity}/{item_id}", status_code=204)
def delete_record(entity: str, item_id: int, db: Session = Depends(get_db)) -> None:
    model_cls = MODEL_REGISTRY.get(entity)
    if not model_cls:
        raise HTTPException(status_code=404, detail=f"Unknown entity '{entity}'")
    instance = db.query(model_cls).filter(model_cls.id == item_id).first()
    if not instance:
        raise HTTPException(status_code=404, detail="Record not found")
    db.delete(instance)
    db.commit()
    return None
'''
    return models_py, routes_py


def build_openapi_spec(project, schema, modules: list) -> dict:
    """Build an OpenAPI 3.1.0 JSON contract from generated database entities and modules."""
    _, entity_metas = _build_generated_models_py(
        schema.tables_spec if schema and getattr(schema, "tables_spec", None) else [],
        modules,
    )
    paths = {
        "/health": {
            "get": {
                "summary": "Service health check",
                "responses": {"200": {"description": "Healthy"}},
            }
        }
    }
    schemas = {}

    for slug, cls_name, field_names in entity_metas:
        props = {"id": {"type": "integer"}}
        for fname in field_names:
            props[fname] = {"type": "string"}
        schemas[cls_name] = {"type": "object", "properties": props}
        schemas[f"{cls_name}Create"] = {"type": "object", "properties": {k: v for k, v in props.items() if k != "id"}}

        paths[f"/api/v1/{slug}"] = {
            "get": {
                "summary": f"List {slug} records",
                "responses": {
                    "200": {
                        "description": "Success",
                        "content": {"application/json": {"schema": {"type": "array", "items": {"$ref": f"#/components/schemas/{cls_name}"}}}},
                    }
                },
            },
            "post": {
                "summary": f"Create {slug} record",
                "requestBody": {
                    "required": True,
                    "content": {"application/json": {"schema": {"$ref": f"#/components/schemas/{cls_name}Create"}}},
                },
                "responses": {"201": {"description": "Created"}},
            },
        }
        paths[f"/api/v1/{slug}/{{record_id}}"] = {
            "parameters": [{"name": "record_id", "in": "path", "required": True, "schema": {"type": "integer"}}],
            "delete": {
                "summary": f"Delete {slug} record",
                "responses": {"204": {"description": "Deleted"}},
            },
        }

    return {
        "openapi": "3.1.0",
        "info": {
            "title": f"{project.name} API",
            "version": "1.0.0",
            "description": project.description or f"Generated REST API specification ({settings.BRAND_NAME})",
        },
        "paths": paths,
        "components": {"schemas": schemas},
    }


def _build_generated_react_app(project_name: str, project_category: str) -> str:
    safe_name = project_name.replace('"', '\\"')
    safe_cat = (project_category or "Web Application").replace('"', '\\"')
    accent = settings.BRAND_ACCENT_HEX or "#4f46e5"
    return f'''import React, {{ useState }} from 'react';
import screensData from './screens.json';

export default function App() {{
  const screens = screensData || [];
  const [activeIndex, setActiveIndex] = useState(0);
  const [search, setSearch] = useState('');
  const [recordsByScreen, setRecordsByScreen] = useState({{}});
  const [newEntryName, setNewEntryName] = useState('');

  const currentScreen = screens[activeIndex] || screens[0];
  const baseRows = currentScreen?.sample_data || [];
  const rows = recordsByScreen[activeIndex] || baseRows;
  const filteredRows = rows.filter((r) =>
    !search || JSON.stringify(r).toLowerCase().includes(search.toLowerCase())
  );

  const handleAdd = (e) => {{
    e.preventDefault();
    if (!newEntryName.trim()) return;
    const next = [
      {{ id: `REC-${{rows.length + 101}}`, name: newEntryName.trim(), status: 'Active' }},
      ...rows,
    ];
    setRecordsByScreen({{ ...recordsByScreen, [activeIndex]: next }});
    setNewEntryName('');
  }};

  return (
    <div style={{{{ minHeight: '100vh', backgroundColor: '#0f172a', color: '#f8fafc', fontFamily: 'system-ui, sans-serif' }}}}>
      <header style={{{{ padding: '16px 24px', backgroundColor: '#1e293b', borderBottom: '1px solid #334155', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}}}>
        <div>
          <h1 style={{{{ margin: 0, fontSize: 18, fontWeight: 700 }}}}>{safe_name}</h1>
          <span style={{{{ fontSize: 12, color: '#94a3b8' }}}}>{safe_cat}</span>
        </div>
        <nav style={{{{ display: 'flex', gap: 8, flexWrap: 'wrap' }}}}>
          {{screens.map((s, idx) => (
            <button
              key={{s.id || idx}}
              onClick={{() => setActiveIndex(idx)}}
              style={{{{
                padding: '8px 14px',
                borderRadius: 8,
                border: 'none',
                cursor: 'pointer',
                fontWeight: 600,
                fontSize: 12,
                backgroundColor: activeIndex === idx ? '#4f46e5' : '#334155',
                color: '#fff',
              }}}}
            >
              {{s.title || `Screen ${{idx + 1}}`}}
            </button>
          ))}}
        </nav>
      </header>

      <main style={{{{ maxWidth: 1100, margin: '0 auto', padding: 24 }}}}>
        {{currentScreen ? (
          <div style={{{{ display: 'grid', gap: 20 }}}}>
            <div style={{{{ backgroundColor: '#1e293b', padding: 20, borderRadius: 12, border: '1px solid #334155' }}}}>
              <h2 style={{{{ margin: '0 0 6px 0', fontSize: 20 }}}}>{{currentScreen.title}}</h2>
              <p style={{{{ margin: 0, color: '#94a3b8', fontSize: 14 }}}}>{{currentScreen.description}}</p>
            </div>

            {{Array.isArray(currentScreen.stats) && currentScreen.stats.length > 0 && (
              <div style={{{{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: 12 }}}}>
                {{currentScreen.stats.map((st, idx) => (
                  <div key={{idx}} style={{{{ backgroundColor: '#1e293b', padding: 16, borderRadius: 12, border: '1px solid #334155' }}}}>
                    <div style={{{{ fontSize: 12, color: '#94a3b8' }}}}>{{st.label}}</div>
                    <div style={{{{ fontSize: 22, fontWeight: 700, marginTop: 4 }}}}>{{st.value}}</div>
                  </div>
                ))}}
              </div>
            )}}

            {{Array.isArray(currentScreen.columns) && currentScreen.columns.length > 0 && (
              <div style={{{{ backgroundColor: '#1e293b', padding: 20, borderRadius: 12, border: '1px solid #334155' }}}}>
                <div style={{{{ display: 'flex', justifyContent: 'space-between', gap: 12, marginBottom: 16, flexWrap: 'wrap' }}}}>
                  <input
                    value={{search}}
                    onChange={{(e) => setSearch(e.target.value)}}
                    placeholder="Filter records..."
                    style={{{{ padding: '8px 12px', borderRadius: 8, border: '1px solid #475569', backgroundColor: '#0f172a', color: '#f8fafc', minWidth: 220 }}}}
                  />
                  <form onSubmit={{handleAdd}} style={{{{ display: 'flex', gap: 8 }}}}>
                    <input
                      value={{newEntryName}}
                      onChange={{(e) => setNewEntryName(e.target.value)}}
                      placeholder="New record name..."
                      style={{{{ padding: '8px 12px', borderRadius: 8, border: '1px solid #475569', backgroundColor: '#0f172a', color: '#f8fafc' }}}}
                    />
                    <button type="submit" style={{{{ padding: '8px 14px', borderRadius: 8, border: 'none', backgroundColor: '#4f46e5', color: '#fff', fontWeight: 600, cursor: 'pointer' }}}}>
                      Add
                    </button>
                  </form>
                </div>

                <div style={{{{ overflowX: 'auto' }}}}>
                  <table style={{{{ width: '100%', borderCollapse: 'collapse', fontSize: 13 }}}}>
                    <thead>
                      <tr style={{{{ borderBottom: '1px solid #334155', textAlign: 'left', color: '#94a3b8' }}}}>
                        {{currentScreen.columns.map((col, idx) => (
                          <th key={{idx}} style={{{{ padding: '10px 8px' }}}}>{{col.label || col.key || col}}</th>
                        ))}}
                      </tr>
                    </thead>
                    <tbody>
                      {{filteredRows.map((row, rIdx) => (
                        <tr key={{row.id || rIdx}} style={{{{ borderBottom: '1px solid #1e293b' }}}}>
                          {{currentScreen.columns.map((col, cIdx) => {{
                            const key = col.key || String(col).toLowerCase();
                            return <td key={{cIdx}} style={{{{ padding: '10px 8px' }}}}>{{String(row[key] ?? row[Object.keys(row)[cIdx]] ?? '-')}}</td>;
                          }})}}
                        </tr>
                      ))}}
                    </tbody>
                  </table>
                </div>
              </div>
            )}}
          </div>
        ) : (
          <p>No screens configured.</p>
        )}}
      </main>
    </div>
  );
}}
'''


def build_starter_monorepo_zip(project, proto, schema, modules: list) -> bytes:
    """Build a runnable full-stack starter monorepo ZIP archive."""
    screens = proto.screens_spec if proto else []
    tables = schema.tables_spec if schema and schema.tables_spec else []
    sql_ddl = (
        schema.sql_ddl
        if schema and schema.sql_ddl
        else "-- Database DDL\nCREATE TABLE app_records (id SERIAL PRIMARY KEY, title VARCHAR(255));"
    )
    clean_slug = re.sub(r"[^a-z0-9-]+", "-", project.name.lower()).strip("-") or "protogen-app"

    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        openapi_spec = build_openapi_spec(project, schema, modules)
        zip_file.writestr("docs/openapi.json", json.dumps(openapi_spec, indent=2))
        zip_file.writestr(
            "README.md",
            f"""# {project.name} - Full-Stack Starter Monorepo
Generated by {settings.BRAND_NAME} ({settings.BRAND_TAGLINE}).

## Quickstart (Docker)
```bash
docker-compose up --build
```
- Web App: http://localhost:5173
- REST API Docs: http://localhost:8000/docs
- OpenAPI 3.1 Spec: `docs/openapi.json`
""",
        )
        zip_file.writestr(
            "backend/tests/test_generated_api.py",
            """from fastapi.testclient import TestClient
from app.main import app


def test_health_endpoint():
    client = TestClient(app)
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "healthy"
""",
        )

        zip_file.writestr(
            "docker-compose.yml",
            f"""version: '3.8'

services:
  db:
    image: postgres:15-alpine
    container_name: {clean_slug}-postgres
    environment:
      POSTGRES_DB: {clean_slug.replace('-', '_')}_db
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: change_me_in_production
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
""",
        )

        zip_file.writestr("database/init.sql", sql_ddl)

        zip_file.writestr(
            "backend/Dockerfile",
            """FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
""",
        )
        zip_file.writestr(
            "backend/requirements.txt",
            "fastapi>=0.115.0\nuvicorn[standard]>=0.30.0\npydantic>=2.8.0\nsqlalchemy>=2.0.30\npsycopg2-binary>=2.9.9\n",
        )
        models_py, routes_py = _build_generated_routes_py(tables, modules)
        zip_file.writestr(
            "backend/app/database.py",
            """import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
""",
        )
        zip_file.writestr("backend/app/models.py", models_py)
        zip_file.writestr("backend/app/generated_routes.py", routes_py)
        zip_file.writestr(
            "backend/app/main.py",
            f"""from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import Base, engine
import app.models  # noqa: F401
from app.generated_routes import router as generated_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="{project.name} API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(generated_router, prefix="/api/v1", tags=["Generated Entities"])

@app.get("/health")
def health_check():
    return {{"status": "healthy", "service": "{project.name}"}}
""",
        )

        zip_file.writestr(
            "frontend/Dockerfile",
            """FROM node:20-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
""",
        )
        zip_file.writestr(
            "frontend/package.json",
            json.dumps(
                {
                    "name": f"{clean_slug}-frontend",
                    "private": True,
                    "version": "1.0.0",
                    "type": "module",
                    "scripts": {"dev": "vite", "build": "vite build", "preview": "vite preview"},
                    "dependencies": {"react": "^18.3.1", "react-dom": "^18.3.1"},
                    "devDependencies": {"@vitejs/plugin-react": "^4.3.4", "vite": "^5.4.11"},
                },
                indent=2,
            ),
        )
        zip_file.writestr(
            "frontend/vite.config.js",
            """import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: { port: 5173 },
});
""",
        )
        zip_file.writestr("frontend/src/screens.json", json.dumps(screens, indent=2))
        zip_file.writestr(
            "frontend/src/App.jsx",
            _build_generated_react_app(project.name, project.category),
        )
        zip_file.writestr(
            "frontend/src/main.jsx",
            """import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App.jsx';

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
""",
        )
        zip_file.writestr(
            "frontend/index.html",
            f"""<!DOCTYPE html>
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
""",
        )

    zip_buffer.seek(0)
    return zip_buffer.getvalue()
