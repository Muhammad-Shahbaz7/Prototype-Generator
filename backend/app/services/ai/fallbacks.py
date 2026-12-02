from typing import Any, Dict, List

from backend.app.core.config import settings
from backend.app.services.ai.senior_engineering import build_senior_engineering_artifacts


def generate_implementation_guide(
    project_title: str,
    project_category: str,
    raw_text: str,
    user_roles: List[Dict[str, Any]],
    functional_reqs: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Synthesize a structured enterprise implementation blueprint and beginner-friendly
    step-by-step roadmap tailored to regional payment gateways and compliance frameworks.
    """
    combined = f"{project_title} {project_category} {raw_text}".lower()

    if any(w in combined for w in ["dubai", "uae", "abu dhabi", "sharjah", "emirates", "aed", "rera", "ejari", "fta", "gcc"]):
        region_name = "United Arab Emirates (UAE) & GCC"
        gateways = "Network International, Telr, PayTabs, Stripe UAE, Tabby, Tamara"
        compliance = "UAE PDPL (Federal Decree-Law No. 45/2021), DIFC/ADGM Data Protection, NESA IAS / DESC Cloud Controls, FTA 5% VAT"
        currency_locale = "AED (English enterprise standard, 5% VAT + TRN invoice compliance)"
    elif any(w in combined for w in ["uk", "united kingdom", "london", "europe", "germany", "france", "euro", "gbp"]):
        region_name = "UK & European Union (EU)"
        gateways = "Stripe, GoCardless (Bacs / SEPA Direct Debit), Mollie, Klarna, Adyen"
        compliance = "EU GDPR (General Data Protection Regulation), UK Data Protection Act 2018, PSD2 SCA (Strong Customer Authentication)"
        currency_locale = "EUR / GBP (English enterprise locale with GDPR data erasure controls)"
    elif any(w in combined for w in ["pakistan", "pkr", "lahore", "karachi", "islamabad"]):
        region_name = "Pakistan (South Asia)"
        gateways = "JazzCash, EasyPaisa, NayaPay, SadaPay, HBL Pay, Stripe (Cross-Border)"
        compliance = "SECP Digital Guidelines, SBP Digital Payments Framework, PECA 2016 Data Protection"
        currency_locale = "PKR (English enterprise interface)"
    elif any(w in combined for w in ["india", "inr", "delhi", "mumbai", "bangalore"]):
        region_name = "India"
        gateways = "Razorpay, Cashfree, UPI, Stripe India"
        compliance = "DPDP Act 2023, RBI Payment Tokenization Mandate"
        currency_locale = "INR (English enterprise locale)"
    else:
        region_name = "Global / UAE & International Enterprise"
        gateways = "Stripe (Cards, Apple Pay, Google Pay), Network International, PayTabs, Adyen"
        compliance = "SOC-2 Type II, ISO 27001, UAE PDPL, PCI-DSS Level 1"
        currency_locale = "AED / USD multi-currency English enterprise locale"

    arch_overview = (
        f"Production-Grade Decoupled 3-Tier Enterprise Architecture designed for {project_title}: "
        "1) Client Presentation Tier: Modern React 18 Single-Page Application (SPA) with Vite and Tailwind CSS delivering sub-100ms UI interactions; "
        "2) Application & API Tier: High-concurrency Python FastAPI REST API with Pydantic v2 data validation, JWT stateless session authentication, and role-based middleware guards; "
        "3) Persistence & Storage Tier: ACID-compliant PostgreSQL 15+ relational database with foreign key integrity, indexed query planners, and Redis in-memory cache for ultra-fast session validation."
    )

    tech_stack = [
        {
            "component": "Frontend Web Application",
            "recommended_tech": "React 18 + Vite + Tailwind CSS + Lucide Icons",
            "beginner_reason": "Vite provides instantaneous dev server start (<300ms) with Hot Module Replacement (HMR). Tailwind eliminates CSS file clutter through clean utility classes, and React components are modular and easy for beginners to debug."
        },
        {
            "component": "Backend REST API Engine",
            "recommended_tech": "Python FastAPI + Pydantic v2 + SQLAlchemy 2.0",
            "beginner_reason": "FastAPI automatically generates live, interactive Swagger documentation at http://localhost:8000/docs so beginners can test every endpoint in the browser without writing frontend code first. Pydantic catches invalid inputs automatically."
        },
        {
            "component": "Primary Database",
            "recommended_tech": "PostgreSQL 15+ (with SQLite fallback for instant local setup)",
            "beginner_reason": "PostgreSQL is the global industry standard for enterprise data integrity, foreign keys, and complex queries. SQLite provides zero-setup local development so beginners can code offline without installing database servers."
        },
        {
            "component": "Caching & Background Jobs",
            "recommended_tech": "Redis + FastAPI BackgroundTasks / Celery",
            "beginner_reason": "Allows beginners to offload slow operations (sending emails, processing uploads, third-party payment webhooks) into background threads without freezing the user's web page."
        },
        {
            "component": "Authentication & Security",
            "recommended_tech": "Stateless JWT (JSON Web Tokens) with Passlib (bcrypt)",
            "beginner_reason": "No complex server session stores required. Tokens are cryptographically signed, self-contained, and work identically across web browsers, mobile apps, and third-party APIs."
        },
        {
            "component": "DevOps & Containerization",
            "recommended_tech": "Docker + Docker Compose",
            "beginner_reason": "Solves the 'it works on my computer' dilemma. A single 'docker-compose up' command launches the frontend, backend, and PostgreSQL containers identically on Windows, Mac, or Linux."
        },
    ]

    folder_structure = """my-enterprise-project/
├── .env.example                # Template for environment variables (DB URLs, API keys, JWT secret)
├── .gitignore                  # Prevents committing secrets, virtual environments, and node_modules
├── docker-compose.yml          # Single-command orchestration for Frontend, Backend, and Database
├── README.md                   # Complete architectural guide & beginner onboarding instructions
├── backend/                    # Python FastAPI REST API Backend
│   ├── app/
│   │   ├── main.py             # Application entrypoint, CORS configuration & lifecycle events
│   │   ├── core/
│   │   │   ├── config.py       # Pydantic BaseSettings loading .env configuration securely
│   │   │   ├── database.py     # SQLAlchemy engine, sessionmaker, and Base declarative model
│   │   │   └── security.py     # bcrypt password hashing & JWT token generation utilities
│   │   ├── models/             # Database ORM Entity classes (SQLAlchemy)
│   │   │   ├── __init__.py     # Model registry exporting all tables for Alembic migrations
│   │   │   └── domain.py       # Primary entities, foreign keys, relationships, and audit timestamps
│   │   ├── schemas/            # Pydantic request & response validation schemas
│   │   │   ├── user.py         # User login, registration, and profile schemas
│   │   │   └── domain.py       # Create, Update, and Response payload schemas
│   │   ├── api/
│   │   │   ├── deps.py         # Reusable dependencies (get_db, get_current_user, require_role)
│   │   │   └── v1/
│   │   │       ├── api.py      # Master route aggregator mounting all endpoint routers
│   │   │       └── endpoints/  # Dedicated controllers for each business module
│   │   │           ├── auth.py # /login, /register, /me endpoints
│   │   │           └── core.py # Business operations, search, filters, CRUD endpoints
│   │   └── services/           # Reusable business logic, external API integrations, email dispatch
│   ├── requirements.txt        # Pinned Python package dependencies
│   └── Dockerfile              # Production Python containerization file
└── frontend/                   # React + Vite Interactive Frontend Web App
    ├── index.html              # HTML shell & responsive viewport meta tags
    ├── vite.config.js          # Vite build configuration & local API reverse proxy
    ├── tailwind.config.js      # Design tokens, custom color palette, and dark mode configuration
    ├── package.json            # Node.js project manifest and npm scripts
    └── src/
        ├── main.jsx            # React root mount point
        ├── App.jsx             # Top-level route definition & navigation shell
        ├── services/
        │   └── api.js          # Centralized Axios/Fetch API client with auth token headers
        ├── components/         # Reusable UI widgets (Navbar, Modals, StatCards, SearchBars)
        └── pages/              # Screen views (Dashboard, RecordsList, Settings, DetailView)"""

    roadmap = [
        {
            "phase_number": 1,
            "phase_name": "Phase 1: Environment & Project Setup",
            "goal": "Initialize the monorepo workspace, version control, and isolate dependencies.",
            "beginner_instructions": (
                "Step 1: Open your terminal and create your root folder. Initialize Git so you can track every change.\n"
                "Step 2: Create a Python virtual environment inside `backend/venv` and activate it. This isolates your packages from your system Python.\n"
                "Step 3: Install FastAPI, Uvicorn, SQLAlchemy, Pydantic, Passlib, and Jose.\n"
                "Step 4: Use Vite to scaffold your React frontend with `npm create vite@latest frontend -- --template react`, then install Tailwind CSS.\n"
                "Pro-Tip: Always create `.env.example` first so your teammates know which environment variables to configure."
            ),
            "terminal_commands": [
                "mkdir my-enterprise-project && cd my-enterprise-project",
                "git init",
                "python -m venv backend/venv",
                ".\\backend\\venv\\Scripts\\activate  # On Windows (or 'source backend/venv/bin/activate' on Mac/Linux)",
                "pip install fastapi uvicorn[standard] sqlalchemy psycopg2-binary pydantic python-jose[cryptography] passlib[bcrypt] python-multipart httpx",
                "pip freeze > backend/requirements.txt",
                "npm create vite@latest frontend -- --template react",
                "cd frontend && npm install && npm install -D tailwindcss postcss autoprefixer && npx tailwindcss init -p",
            ],
            "key_files_to_create": [
                ".gitignore",
                ".env.example",
                "backend/requirements.txt",
                "frontend/package.json",
                "frontend/tailwind.config.js",
            ],
        },
        {
            "phase_number": 2,
            "phase_name": "Phase 2: Relational Database Modeling & Migration",
            "goal": "Design normalized tables, foreign keys, indexes, and automated schema migration.",
            "beginner_instructions": (
                "Step 1: In `backend/app/core/database.py`, configure your SQLAlchemy `engine` and `sessionmaker`. Use a fallback to local SQLite so beginners can develop immediately without configuring a database server.\n"
                "Step 2: In `backend/app/models/`, create your database tables as Python classes inheriting from `Base`. Add primary keys (`id = Column(Integer, primary_key=True)`), foreign keys, and indexes on fields you will search by (such as `email` or `status`).\n"
                "Step 3: Always include `created_at` and `updated_at` timestamps on every table for enterprise audit compliance.\n"
                "Step 4: In `main.py`, run `Base.metadata.create_all(bind=engine)` to auto-create tables on startup."
            ),
            "terminal_commands": [
                "python -c \"from backend.app.core.database import Base, engine; Base.metadata.create_all(bind=engine)\"",
                "# Verify app.db or PostgreSQL connection starts cleanly",
            ],
            "key_files_to_create": [
                "backend/app/core/database.py",
                "backend/app/models/__init__.py",
                "backend/app/models/domain.py",
            ],
        },
        {
            "phase_number": 3,
            "phase_name": "Phase 3: Secure Authentication & Role-Based Access Control (RBAC)",
            "goal": "Implement secure user registration, bcrypt password hashing, and JWT authorization.",
            "beginner_instructions": (
                "Step 1: Never save raw passwords! In `backend/app/core/security.py`, write `get_password_hash(password)` and `verify_password(plain, hashed)` using `bcrypt`.\n"
                "Step 2: Write `create_access_token(data, expires_delta)` using `python-jose` to sign tokens with your SECRET_KEY and HS256 algorithm.\n"
                "Step 3: In `backend/app/api/deps.py`, create a dependency `get_current_user` using FastAPI's `OAuth2PasswordBearer`. It reads the token from the Authorization header, validates the signature, and retrieves the user from the database.\n"
                "Step 4: Build `/api/v1/auth/register` and `/api/v1/auth/login` endpoints."
            ),
            "terminal_commands": [
                "python -c \"import secrets; print('SECRET_KEY=' + secrets.token_hex(32))\"  # Generate production-grade JWT secret",
            ],
            "key_files_to_create": [
                "backend/app/core/security.py",
                "backend/app/api/deps.py",
                "backend/app/schemas/user.py",
                "backend/app/api/v1/endpoints/auth.py",
            ],
        },
        {
            "phase_number": 4,
            "phase_name": "Phase 4: Core REST APIs & Enterprise Business Logic",
            "goal": "Build robust CRUD endpoints, search filters, state transitions, and audit logs.",
            "beginner_instructions": (
                "Step 1: For each functional module, define strict Pydantic schemas in `backend/app/schemas/` for input validation and output formatting.\n"
                "Step 2: Create endpoints in `backend/app/api/v1/endpoints/`. Inject the database session via `db: Session = Depends(get_db)` and user via `current_user: User = Depends(get_current_user)`.\n"
                "Step 3: Implement pagination (`skip: int = 0, limit: int = 50`) and case-insensitive search (`.ilike(f'%{query}%')`) so your database never gets overloaded.\n"
                "Step 4: Test every single endpoint immediately by opening http://localhost:8000/docs in your browser."
            ),
            "terminal_commands": [
                "uvicorn backend.app.main:app --reload --port 8000",
                "# Open browser to: http://localhost:8000/docs to test all endpoints",
            ],
            "key_files_to_create": [
                "backend/app/schemas/domain.py",
                "backend/app/api/v1/endpoints/core.py",
                "backend/app/services/business_logic.py",
            ],
        },
        {
            "phase_number": 5,
            "phase_name": "Phase 5: Interactive Frontend UI & API Client Integration",
            "goal": "Build responsive dashboard screens, search & filter tables, and connect to APIs.",
            "beginner_instructions": (
                "Step 1: In `frontend/src/services/api.js`, set up a centralized API client that attaches `Authorization: Bearer ${token}`.\n"
                "Step 2: Build your master layout with a top navigation bar showing current user details, role badge, and active workspace.\n"
                "Step 3: Create responsive dashboard cards displaying KPIs and operational counters.\n"
                "Step 4: Implement interactive data tables with real-time search, category dropdown filters, and modal dialogs."
            ),
            "terminal_commands": [
                "cd frontend",
                "npm install lucide-react axios",
                "npm run dev",
            ],
            "key_files_to_create": [
                "frontend/src/services/api.js",
                "frontend/src/components/Navbar.jsx",
                "frontend/src/pages/Dashboard.jsx",
                "frontend/src/components/Modal.jsx",
            ],
        },
        {
            "phase_number": 6,
            "phase_name": "Phase 6: Docker Containerization, Testing & Production Deployment",
            "goal": "Package services into Docker containers and deploy seamlessly to any cloud host.",
            "beginner_instructions": (
                "Step 1: Write a multi-stage Dockerfile for the frontend: Stage 1 builds the Vite bundle (`npm run build`), Stage 2 serves static files via Nginx.\n"
                "Step 2: Write a Dockerfile for the backend using `python:3.11-slim`.\n"
                "Step 3: In `docker-compose.yml`, define services for PostgreSQL, Redis, FastAPI, and Nginx.\n"
                "Step 4: Run `docker-compose up --build` to launch the full system."
            ),
            "terminal_commands": [
                "docker-compose up --build -d",
                "docker-compose ps",
                "docker-compose logs -f backend",
            ],
            "key_files_to_create": [
                "backend/Dockerfile",
                "frontend/Dockerfile",
                "docker-compose.yml",
            ],
        },
    ]

    pitfalls = [
        "1. CORS Blocked Requests: If your frontend at http://localhost:5173 cannot reach http://localhost:8000, verify that CORSMiddleware in backend/app/main.py allows your frontend origin with credentials.",
        "2. Leaking Secrets to GitHub: Never commit real .env files containing database credentials or API secrets. Keep .env in .gitignore and provide .env.example.",
        "3. Storing Raw Passwords: Never store unhashed passwords in the database. Always use bcrypt hashing.",
        "4. Unindexed Database Columns: Querying large tables without indexes causes severe latency spikes. Always add index=True on foreign keys, email fields, and status columns.",
        "5. Blocking Synchronous Calls in Async Routes: Never execute blocking operations like time.sleep() or synchronous requests inside async FastAPI endpoints. Use asyncio.sleep() and httpx.AsyncClient.",
        "6. Missing Database Cascading Deletes: When deleting a parent entity, forgetting ondelete='CASCADE' leaves orphan records in child tables.",
    ]

    senior_artifacts = build_senior_engineering_artifacts(
        project_title=project_title,
        project_category=project_category,
        raw_text=raw_text,
        functional_reqs=functional_reqs,
        default_currency=settings.DEFAULT_CURRENCY,
        default_vat_rate=settings.DEFAULT_VAT_RATE,
        data_residency=settings.DATA_RESIDENCY_REGION,
    )

    return {
        "target_region": region_name,
        "architecture_overview": arch_overview,
        "recommended_tech_stack": tech_stack,
        "project_folder_structure": folder_structure,
        "step_by_step_roadmap": roadmap,
        "global_readiness": {
            "region": region_name,
            "localization": currency_locale,
            "regional_payment_gateways": gateways,
            "compliance_and_security": compliance,
        },
        "beginner_pitfalls_to_avoid": pitfalls,
        "senior_engineering": senior_artifacts,
    }
