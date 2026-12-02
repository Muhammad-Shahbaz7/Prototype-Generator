# ⚡ AI Requirements-to-Prototype Generator

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React%2018-61DAFB?style=flat-square&logo=react&logoColor=black)](https://react.dev/)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/Deployment-Docker-2496ED?style=flat-square&logo=docker&logoColor=white)](https://www.docker.com/)
[![Tailwind CSS](https://img.shields.io/badge/Styling-Tailwind%20CSS-38B2AC?style=flat-square&logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)

> An enterprise-grade AI-powered SaaS platform designed to transform raw, unstructured software requirements into formal Software Requirements Specifications (SRS), interactive frontend prototypes, and normalized database schemas in real time.

---

## 📌 Overview

The **AI Requirements-to-Prototype Generator** bridges the gap between client ideation and technical execution. By ingesting natural language descriptions or technical documents, the engine leverages modern LLMs to automatically architect system modules, user stories, relational schemas, and an interactive browser-based UI sandbox with zero manual boilerplate.

---

## 🌟 Key Features

### 🔐 1. Authentication & Workspace Management
* **Role-Based Access Control (RBAC):** Secure JWT authentication supporting `Administrator`, `Project Manager`, and `Developer` permissions.
* **Workspace Lifecycle:** Create, switch, and maintain isolated project workspaces with complete version history and state tracking.

### 🧠 2. Intelligent Requirements Ingestion & Analysis
* **Multi-Format Ingestion:** Ingest raw text prompts, problem statements, or upload project documents (`.pdf`, `.docx`, `.txt`).
* **Deep Specification Extraction:** Automatically identifies system goals, user personas, Functional Requirements (FRs), Non-Functional Requirements (NFRs), and business constraints.
* **Ambiguity Detection:** Generates clarifying questions to resolve underspecified client requirements before prototyping.

### 📐 3. Architecture & Agile Artifact Generation
* **System Modularity:** Automatically maps core architectural components, interface contracts, permissions, and dependencies.
* **Agile User Stories:** Generates standardized user stories (*"As a [role], I want to [action], so that [benefit]"*) complete with verifiable acceptance criteria.
* **Schema Design & ERD:** Generates normalized relational table designs with interactive **Mermaid.js** Entity-Relationship Diagrams and PostgreSQL-ready DDL.

### 🖥️ 4. Interactive Live Prototype Sandbox
* **Responsive Simulation:** Real-time preview with responsive viewport toggles (Desktop, Tablet, Mobile).
* **Interactive Components:** Dynamic dashboard tiles, CRUD data tables, live search, multi-field filtering, and modal workflows.
* **Conversational AI Iteration:** Refine UI components on the fly using natural language instructions (e.g., *"Add a status filter to the payments table"*).

### 📦 5. Export & Audit Trail
* **One-Click Bundles:** Export IEEE-compliant SRS (`.md`), Database Schema (`.sql`), Code Packages (`.zip`), and Machine-readable Specs (`.json`).
* **Iteration History:** Snapshot-based version control with complete AI prompt audit logs.

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 18, Vite, Tailwind CSS, Lucide Icons, Mermaid.js |
| **Backend API** | Python, FastAPI, SQLAlchemy 2.0, Pydantic v2, Uvicorn |
| **Database** | PostgreSQL 15+ (Production) / SQLite (Zero-config local setup) |
| **AI Orchestration** | Gemini API / OpenAI API (with intelligent heuristic fallback) |
| **DevOps & Infra** | Docker, Docker Compose |

---

## 🚀 Quick Start Guide

### Prerequisites
* Python 3.10+
* Node.js 18+ & npm
* Git

---

### 1. Backend Setup

```bash
# 1. Navigate to backend directory
cd backend

# 2. Create and activate virtual environment
# Windows (PowerShell):
python -m venv venv
.\venv\Scripts\Activate.ps1

# Linux / macOS:
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the FastAPI development server
python -m uvicorn backend.app.main:app --reload --port 8000
```

* **Interactive API Docs (Swagger UI):** [http://localhost:8000/api/v1/docs](http://localhost:8000/api/v1/docs)
* **API Health Check:** [http://localhost:8000/api/v1/health](http://localhost:8000/api/v1/health)

---

### 2. Frontend Setup

```bash
# 1. Open a new terminal and navigate to frontend
cd frontend

# 2. Install dependencies
npm install

# 3. Start the Vite development server
npm run dev
```

* **Web Application:** [http://localhost:5173](http://localhost:5173)

---

## 🐳 Docker Deployment

To launch the complete multi-container stack (PostgreSQL, FastAPI, and React behind Nginx reverse proxy) in a single command:

```bash
docker-compose up --build
```

---

## 🧪 Database Migrations & Automated Tests

```bash
# Run Alembic migrations (from backend/)
cd backend
alembic upgrade head

# Run backend test suite (from repository root)
DATABASE_URL="sqlite:///:memory:" python -m unittest discover -s backend/tests -p "test_*.py" -v

# Build frontend production bundle
cd frontend && npm run build
```

---

## 📖 System Documentation

Detailed technical documentation is available in the [`docs/`](docs/) directory:
* [Software Requirements Specification (SRS)](docs/SRS.md)
* [System Architecture & Data Flow](docs/architecture.md)
* [Database Schema & ERD](docs/database-schema.md)
* [REST API Reference](docs/api-endpoints.md)

---

