# System Architecture & Component Design
AI Requirements-to-Prototype Generator (DigitalSofts Version 1.0)

## 1. High-Level Architecture Overview
The application uses a modern decoupled architecture:
- **Frontend Layer**: React 18 SPA bundled with Vite, styled with Tailwind CSS, Lucide icons, and Mermaid.js for interactive ERD rendering.
- **Backend API Layer**: Python FastAPI REST service with Pydantic v2 schemas and SQLAlchemy ORM.
- **Data Persistence**: Relational database supporting SQLite for zero-configuration local development and PostgreSQL for production deployments.
- **AI Engine Layer**: Multi-provider generative AI service supporting Gemini and OpenAI, backed by an intelligent deterministic heuristic analyzer ensuring offline resilience and predictable testing.

```
[ Client Browser (React + Tailwind) ]
                |
                v  REST / JSON (JWT Authenticated)
[ FastAPI Backend Gateway (/api/v1) ]
  ├── /auth          (Register, Login, Role Verification)
  ├── /projects      (Project CRUD, Workspace Management)
  ├── /requirements  (Text Ingestion, Document Upload)
  ├── /generator     (AI Analysis, Modules, Stories, ERD, Prototypes)
  └── /export        (SRS Markdown, SQL DDL, Prototype ZIP, JSON)
                |
     +----------+----------+
     |                     |
     v                     v
[ Relational DB ]     [ AI Engine Layer ]
(PostgreSQL/SQLite)    - Gemini API / OpenAI API
                       - Heuristic Fallback Engine
```

## 2. Implemented SRS Milestones
- **FR-01**: User Authentication & Management (Role-based access: Admin, PM, Developer).
- **FR-02**: Project Management (Create, list, edit, status transitions).
- **FR-03**: Requirements Input & Multi-format Document Ingestion (PDF, DOCX, TXT).
- **FR-04**: AI Requirements Analysis (Objectives, personas, FRs, NFRs, constraints, clarification questions).
- **FR-05**: AI Module & Feature Generator (Inputs, outputs, permissions, dependencies).
- **FR-06**: User Story Generator ("As a [role], I want to [action], so that [benefit]" with acceptance criteria).
- **FR-07**: Database Schema & Interactive ERD (Mermaid.js diagramming and SQL DDL generator).
- **FR-08**: AI Interactive Prototype Engine (Dashboards, CRUD tables, live search & filtering, modal forms).
- **FR-09 & FR-10**: Interactive Prototype Preview & AI Modification Assistant.
- **FR-11**: SRS Documentation Generator.
- **FR-12**: Comprehensive Project Exporters (SRS `.md`, Database `.sql`, Prototype `.zip`, Specs `.json`).
- **FR-13 & FR-14**: Version Management & AI Interaction Audit Logs.
