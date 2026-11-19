# REST API Endpoints Specification
AI Requirements-to-Prototype Generator (DigitalSofts Version 1.0)

Base URL: `/api/v1`

## 1. Authentication & Users
- `POST /auth/register`: Register new user with email, password, full name, and role (`admin`, `project_manager`, `developer`).
- `POST /auth/login`: Form-encoded OAuth2 password grant returning JWT access token.
- `GET /auth/me`: Retrieve authenticated user profile and permissions.
- `PUT /auth/me`: Update profile name or password.
- `GET /auth/users`: List all users (Administrator access required).

## 2. Project Management
- `POST /projects/`: Create a new project.
- `GET /projects/`: List projects authorized for current user.
- `GET /projects/{project_id}`: Retrieve detailed project record.
- `PUT /projects/{project_id}`: Update project metadata.
- `DELETE /projects/{project_id}`: Delete project (Owner or Admin).

## 3. Requirements Ingestion
- `GET /requirements/{project_id}`: Fetch stored raw requirements and analysis.
- `POST /requirements/{project_id}`: Save unstructured requirements, problem statement, and target audience.
- `POST /requirements/{project_id}/upload-document`: Upload PDF, DOCX, or TXT file with automated text extraction.

## 4. AI Generators
- `POST /projects/{project_id}/ai/analyze`: Execute AI requirements analysis (FR-04).
- `POST /projects/{project_id}/ai/modules`: Generate architectural modules (FR-05).
- `GET /projects/{project_id}/modules`: Fetch generated modules.
- `POST /projects/{project_id}/ai/stories`: Generate agile user stories with acceptance criteria (FR-06).
- `GET /projects/{project_id}/stories`: Fetch user stories.
- `PUT /projects/{project_id}/stories/{story_id}`: Edit user story.
- `POST /projects/{project_id}/ai/database`: Generate relational tables, Mermaid ERD, and SQL (FR-07).
- `GET /projects/{project_id}/database`: Retrieve schema and visual ERD.
- `POST /projects/{project_id}/ai/prototype`: Generate interactive UI prototype screens (FR-08).
- `GET /projects/{project_id}/prototype`: Fetch prototype screens.
- `POST /projects/{project_id}/ai/prototype/modify`: AI natural language screen modification (FR-10).
- `GET /projects/{project_id}/versions`: Fetch prototype version history (FR-13).

## 5. Exporters & Documentation
- `GET /projects/{project_id}/export/srs-markdown`: Download complete IEEE-style SRS specification document.
- `GET /projects/{project_id}/export/sql`: Download ready-to-run PostgreSQL DDL script.
- `GET /projects/{project_id}/export/prototype-zip`: Download packaged React prototype source code ZIP.
- `GET /projects/{project_id}/export/json`: Download full structured JSON project data.
