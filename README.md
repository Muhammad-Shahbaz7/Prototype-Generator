# AI Requirements-to-Prototype Generator
> **DigitalSofts Internship Project — Version 1.0**

A modern SaaS web application designed to transform unstructured natural-language software requirements provided by clients into structured software specifications (SRS) and interactive frontend prototypes using Generative AI.

---

## 🌟 Key Functional Features
- **FR-01: Authentication & Role Management**: Secure JWT authentication supporting `Administrator`, `Project Manager`, and `Developer` roles.
- **FR-02: Project Management**: Create, edit, switch, and maintain project workspaces with lifecycle status tracking.
- **FR-03: Multi-Input Requirements Ingestion**: Natural-language text prompt, problem statement, target audience, and document parser supporting `.pdf`, `.docx`, and `.txt`.
- **FR-04: AI Requirements Analysis**: Automatic extraction of system purpose, user personas, functional specs (FRs), non-functional specs (NFRs), business rules, constraints, and ambiguity-detecting clarification questions.
- **FR-05: AI Module & Feature Generator**: Automatic identification of core architectural modules, inputs, outputs, permissions, and dependencies.
- **FR-06: Agile User Story Generator**: Generates user stories in standard format: *"As a [user role], I want to [action], so that [business benefit]"* with verifiable acceptance criteria.
- **FR-07: Database Schema & Visual ERD**: Relational table designs (primary keys, foreign keys, types) with interactive visual Mermaid.js Entity-Relationship Diagrams and PostgreSQL DDL export.
- **FR-08 & FR-09: Live Interactive Prototype Sandbox**: Simulated application environment with responsive desktop/tablet/mobile views, interactive dashboard tiles, CRUD tables with live search, filtering, and modal entry creation.
- **FR-10: AI-Assisted Natural Language Modification**: Conversational modification assistant (e.g. *"Add a search bar with filters for class and section"*, *"Add a payment tracking module"*).
- **FR-11: SRS Documentation Generator**: Generates formatted IEEE-style Software Requirements Specification document.
- **FR-12: Full Project Exporters**: Download SRS (`.md`), Database DDL (`.sql`), Prototype Code Package (`.zip`), and Machine-readable Specs (`.json`).
- **FR-13 & FR-14: Version Control & AI Audit History**: Full snapshot tracking across prototype iterations with audit trails.

---

## 🛠️ Technology Stack
- **Frontend**: React 18, Vite, Tailwind CSS, Lucide Icons, Mermaid.js
- **Backend API**: Python FastAPI, SQLAlchemy 2.0, Pydantic v2, Uvicorn
- **Database**: SQLite (default local zero-friction setup) / PostgreSQL 15+
- **AI Engine**: Gemini API / OpenAI API with smart heuristic zero-setup fallback
- **Containerization**: Docker & Docker Compose

---

## 🚀 Quick Start Guide

### 1. Backend Setup
```bash
# Navigate to backend directory
cd backend

# Activate virtual environment (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Start the FastAPI server
python -m uvicorn backend.app.main:app --reload --port 8000
```
- Interactive Swagger API Documentation: [http://localhost:8000/api/v1/docs](http://localhost:8000/api/v1/docs)
- Health Check: [http://localhost:8000/api/v1/health](http://localhost:8000/api/v1/health)

### 2. Frontend Setup
```bash
# Open a new terminal in the frontend directory
cd frontend

# Start the Vite development server
npm run dev
```
- Open your browser to [http://localhost:5173](http://localhost:5173)

---

## 🐳 Docker Deployment (Single Command)
```bash
docker-compose up --build
```
This spins up PostgreSQL, the FastAPI API service, and the React frontend.

---

## 📚 Documentation
- [Software Requirements Specification (SRS)](docs/SRS.md)
- [System Architecture](docs/architecture.md)
- [Database Schema & ERD](docs/database-schema.md)
- [REST API Endpoints](docs/api-endpoints.md)
