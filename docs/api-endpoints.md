# REST API Endpoints Specification
AI Requirements-to-Prototype Generator (DigitalSofts Version 1.0)

Base URL: `/api/v1`

## 1. Authentication & Users
- `GET /auth/admin-exists`: Public check returning whether an Administrator account is already registered.
- `POST /auth/register`: Register new user with validated email, password (>= 6 chars), full name, and role (`admin`, `project_manager`, `developer`), returning access + refresh tokens.
- `POST /auth/login`: Form-encoded OAuth2 password grant returning JWT access + refresh tokens.
- `POST /auth/refresh`: Rotate and exchange a valid refresh token for new access + refresh tokens.
- `POST /auth/logout`: Revoke the active access token (and optional refresh token) server-side.
- `POST /auth/forgot-password`: Request a short-lived password reset token without disclosing account existence.
- `POST /auth/reset-password`: Verify reset token, update user password, and revoke the reset token.
- `GET /auth/me`: Retrieve authenticated user profile and permissions.
- `PUT /auth/me`: Update profile name, email, or password.
- `GET /auth/users`: List all users (Administrator access required).
- `PUT /auth/users/{user_id}/role`: Change user role (Administrator access required).
- `PUT /auth/users/{user_id}/status`: Activate or deactivate a user account (Administrator access required).
- `GET /auth/system/stats`: System-wide metrics breakdown (Administrator access required).
- `GET /auth/audit-logs`: Filterable immutable governance audit log feed (Administrator access required).

## 2. Organizations, Project Management & Team Access
- `GET /orgs/`: List multi-tenant organizations visible to the caller.
- `POST /orgs/`: Create an organization workspace with optional AI token budget (PM or Admin).
- `POST /projects/`: Create a new project (Project Manager or Admin).
- `GET /projects/?scope=mine|all`: List projects owned by or assigned to the user (`scope=all` for Admin).
- `GET /projects/{project_id}`: Retrieve detailed project record.
- `PUT /projects/{project_id}`: Update project metadata and lifecycle status (Owner or Admin).
- `DELETE /projects/{project_id}`: Delete project (Owner or Admin).
- `GET /projects/{project_id}/members`: List assigned team members for the project.
- `POST /projects/{project_id}/members`: Assign an existing registered user to the project by email (Owner or Admin).
- `DELETE /projects/{project_id}/members/{member_user_id}`: Remove a team member from the project (Owner or Admin).
- `GET /projects/{project_id}/comments`: List stakeholder review comments on a project.
- `POST /projects/{project_id}/comments`: Post a section-tagged review comment (`general`, `requirements`, `architecture`, `modules`, `stories`, `database`, `prototype`).
- `PATCH /projects/{project_id}/comments/{comment_id}/resolve`: Toggle resolved status on a review comment.
- `POST /projects/{project_id}/approve`: Formally approve specification (`SPEC_APPROVED`) with optional sign-off note (Owner, PM, or Admin).
- `GET /projects/{project_id}/activity`: Unified chronological project timeline across audit logs, comments, and AI generations.
- `GET /projects/{project_id}/jobs`: Persistent AI pipeline job execution records (`status`, `current_stage`, `progress_pct`).
- `POST /projects/{project_id}/integrations/jira-sync`: Prepare Jira Cloud bulk issue sync payload (or push live issues with credentials).
- `POST /projects/{project_id}/integrations/github-push`: Prepare generated monorepo commit tree manifest for GitHub push.

## 3. Requirements Ingestion
- `GET /requirements/{project_id}`: Fetch stored raw requirements and analysis.
- `POST /requirements/{project_id}`: Save unstructured requirements, problem statement, and target audience.
- `POST /requirements/{project_id}/upload-document`: Upload PDF, DOCX, or TXT file with automated text extraction.

## 4. AI Generators
- `POST /projects/{project_id}/ai/analyze`: Execute AI requirements analysis (FR-04).
- `POST /projects/{project_id}/ai/clarify`: Re-synthesize architecture using clarification answers.
- `GET /projects/{project_id}/traceability`: Compute end-to-end Functional Requirement -> Module -> Story -> Table -> Screen traceability coverage.
- `POST /projects/{project_id}/ai/modules`: Generate architectural modules (FR-05).
- `GET /projects/{project_id}/modules`: Fetch generated modules.
- `POST /projects/{project_id}/ai/stories`: Generate agile user stories with acceptance criteria (FR-06).
- `GET /projects/{project_id}/stories`: Fetch user stories.
- `PUT /projects/{project_id}/stories/{story_id}`: Edit user story.
- `POST /projects/{project_id}/ai/database`: Generate relational tables, Mermaid ERD, and SQL (FR-07).
- `GET /projects/{project_id}/database`: Retrieve schema and visual ERD.
- `POST /projects/{project_id}/ai/prototype`: Generate interactive UI prototype screens (FR-08).
- `POST /projects/{project_id}/ai/pipeline/stream`: Execute and stream real-time SSE progress for the full 5-step AI pipeline (`analysis` -> `modules` -> `stories` -> `database` -> `prototype`).
- `GET /projects/{project_id}/prototype`: Fetch prototype screens and share link state.
- `PUT /projects/{project_id}/prototype/screens`: Persist visual editor layout changes as a new prototype version snapshot.
- `POST /projects/{project_id}/prototype/share`: Enable/generate a public read-only prototype share link (Owner, PM, or Admin).
- `DELETE /projects/{project_id}/prototype/share`: Revoke public prototype share link (Owner, PM, or Admin).
- `POST /projects/{project_id}/ai/prototype/modify`: AI natural language screen modification (FR-10).
- `GET /projects/{project_id}/versions`: Fetch prototype version history (FR-13).
- `GET /projects/{project_id}/versions/{version_number}/compare`: Compare version snapshot against previous version.
- `POST /projects/{project_id}/versions/{version_number}/restore`: Restore a previous prototype snapshot.
- `GET /projects/{project_id}/ai/history`: Fetch AI interaction audit history (FR-14).

## 5. Exporters & Documentation
- `GET /projects/{project_id}/export/srs-markdown`: Download complete IEEE-style SRS specification document.
- `GET /projects/{project_id}/export/srs-pdf`: Download formatted SRS PDF report.
- `GET /projects/{project_id}/export/srs-docx`: Download styled SRS Word document.
- `GET /projects/{project_id}/export/sql`: Download ready-to-run PostgreSQL DDL script.
- `GET /projects/{project_id}/export/prototype-zip`: Download runnable full-stack starter monorepo ZIP (with generated SQLAlchemy ORM models, OpenAPI 3.1 spec, and starter tests).
- `GET /projects/{project_id}/export/stories-csv`: Download Jira/Linear-ready CSV backlog of user stories and acceptance criteria.
- `GET /projects/{project_id}/export/openapi`: Download generated OpenAPI 3.1.0 REST specification JSON.
- `GET /projects/{project_id}/export/json`: Download full structured JSON project data.

## 6. Public & System
- `GET /public/prototypes/{share_token}`: Public read-only prototype preview (only when sharing is enabled).
- `GET /public/prototypes/{share_token}/comments`: List external stakeholder feedback on a shared prototype.
- `POST /public/prototypes/{share_token}/comments`: Submit rate-limited external stakeholder feedback on a shared prototype.
- `GET /system/config`: Runtime non-secret branding, locale/currency defaults, compliance profile, and starter templates.
- `GET /health`: Service and database connectivity probe (`200` healthy / `503` degraded).
- `GET /metrics`: Runtime HTTP request counts, status distribution, and average latency telemetry.
- `GET /metrics/prometheus`: Prometheus text-format runtime HTTP telemetry exposition.

> All endpoints attach `X-Request-ID` and `X-Process-Time-Ms` response headers. Auth and AI endpoints enforce sliding-window rate limits (`429 Too Many Requests`).
