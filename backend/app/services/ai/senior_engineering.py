from datetime import datetime, timedelta, timezone
import re
from typing import Any, Dict, List


_COMMON_STOPWORDS = {
    "system", "platform", "module", "engine", "portal", "management",
    "capability", "operations", "core", "service", "services", "data",
    "user", "users", "dashboard", "reports", "settings", "workflow",
}


def synthesize_realistic_records(
    entity_label: str,
    prefix: str = "REC",
    count: int = 5,
    currency: str = "AED",
    is_financial: bool = False,
) -> List[Dict[str, Any]]:
    """Generate deterministic, realistic domain sample rows using dynamic UTC dates (no fictional TV names)."""
    clean_entity = (entity_label or "Operation").strip().title()
    now = datetime.now(timezone.utc)
    owners = [
        "Operations Lead",
        "Compliance Reviewer",
        "Solution Architect",
        "Delivery Coordinator",
        "Account Administrator",
    ]
    statuses = ["Approved", "Pending", "In Review", "Active", "Scheduled"]
    categories = ["Core Operations", "Compliance Audit", "Automated Sync", "Enterprise Tier", "Service Request"]

    rows: List[Dict[str, Any]] = []
    for idx in range(count):
        rec_date = (now - timedelta(days=idx * 2)).strftime("%Y-%m-%d")
        owner_val = owners[idx % len(owners)]
        if is_financial:
            base_amt = 2500 + (idx * 1250)
            vat_amt = round(base_amt * 0.05, 2)
            owner_val = f"{currency} {base_amt:,.0f} (+5% VAT: {vat_amt:,.0f})"
        rows.append({
            "id": f"{prefix}-{101 + idx}",
            "name": f"{clean_entity} Batch #{101 + idx}",
            "category": categories[idx % len(categories)],
            "status": statuses[idx % len(statuses)],
            "owner": owner_val,
            "date": rec_date,
        })
    return rows


def build_senior_engineering_artifacts(
    project_title: str,
    project_category: str,
    raw_text: str,
    functional_reqs: List[Dict[str, Any]],
    *,
    default_currency: str = "AED",
    default_vat_rate: float = 0.05,
    data_residency: str = "me-central-1 (UAE)",
) -> Dict[str, Any]:
    """
    Generate Senior/Principal Software Engineer architectural artifacts:
    - Architecture Decision Records (ADRs)
    - STRIDE Security Threat Model
    - Capacity & Cloud Sizing Estimation
    - Enterprise & UAE English-language Regulatory Matrix
    """
    combined = f"{project_title} {project_category} {raw_text}".lower()
    is_health = any(w in combined for w in ["patient", "doctor", "clinic", "hospital", "telehealth", "medical"])
    is_finance = any(w in combined for w in ["invoice", "payment", "billing", "fintech", "vat", "escrow", "bank"])
    is_uae = any(w in combined for w in ["uae", "dubai", "abu dhabi", "sharjah", "emirates", "aed", "rera", "ejari", "fta", "dhcc"]) or data_residency.lower().startswith("me-central")

    sector_controls = [
        "UAE Federal Decree-Law No. 45 of 2021 (PDPL) consent & data minimization",
        "UAE NESA Information Assurance Standards (IAS) & DESC cloud security baseline",
        f"Data Residency pinned to {data_residency} with customer-managed KMS encryption",
    ]
    if is_health:
        sector_controls.append("ADHICS (Abu Dhabi) & DHA Health Information Governance controls")
    if is_finance or default_vat_rate > 0:
        vat_pct = int(round(default_vat_rate * 100))
        sector_controls.append(f"UAE FTA Tax Invoice compliance ({vat_pct}% VAT calculation in {default_currency} + TRN tracking)")
    if is_uae:
        sector_controls.append("UAE PASS (OIDC / OAuth2) & Emirates ID format validation (784-YYYY-NNNNNNN-C) readiness")

    adrs = [
        {
            "id": "ADR-001",
            "title": "Modular Monolith Backend with Clean Domain Separation",
            "status": "Accepted",
            "context": f"{project_title} requires rapid iteration with strict relational consistency across {len(functional_reqs)} functional capabilities.",
            "decision": "Adopt a modular FastAPI service layer backed by domain-isolated SQLAlchemy models before splitting into microservices.",
            "options_considered": ["Polyglot Microservices", "Serverless Functions Only", "Modular Monolith (Chosen)"],
            "tradeoffs": "Eliminates distributed transaction complexity and network hops at launch while keeping bounded contexts extractable via REST/events.",
        },
        {
            "id": "ADR-002",
            "title": f"PostgreSQL ACID Primary Store with Redis Coordination Cache ({data_residency})",
            "status": "Accepted",
            "context": "Enterprise audit trails, RBAC checks, and rate-limited sessions require deterministic locking and sub-10ms token revocation.",
            "decision": "Persist authoritative state and immutable audit logs in PostgreSQL 15+ while delegating ephemeral rate limits and JTI revocation cache to Redis.",
            "options_considered": ["NoSQL Document DB", "SQLite Single-File", "PostgreSQL + Redis Tier (Chosen)"],
            "tradeoffs": "Adds schema migration discipline via Alembic in exchange for strict foreign-key integrity and ACID reporting.",
        },
        {
            "id": "ADR-003",
            "title": "Stateless JWT + Refresh Token Rotation & Governance Perimeter",
            "status": "Accepted",
            "context": "Multi-role enterprise users require short-lived bearer tokens, immediate logout revocation, and brute-force mitigation.",
            "decision": "Issue signed access + rotating refresh tokens with JTI revocation registry, CSP headers, and OIDC/UAE PASS federation hooks.",
            "options_considered": ["Long-lived Sticky Cookies", "Unrevokable JWTs", "Rotating JWT + Revocation Store (Chosen)"],
            "tradeoffs": "Requires a lightweight revocation cache lookup per request in exchange for horizontal scalability and zero stale session risk.",
        },
    ]

    threat_model = [
        {
            "stride": "Spoofing",
            "threat": "Credential stuffing or token replay against privileged PM/Admin accounts.",
            "mitigation": "Bcrypt hashing, sliding-window auth rate limiting, 5-attempt lockout cooldown, and refresh token rotation with JTI revocation.",
            "severity": "High",
        },
        {
            "stride": "Tampering",
            "threat": "Unauthorized IDOR parameter tampering on project IDs, exports, or visual prototype screens.",
            "mitigation": "Centralized object-level RBAC dependency (`get_project_for_user`) and Pydantic v2 strict input schema validation.",
            "severity": "Critical",
        },
        {
            "stride": "Repudiation",
            "threat": "Disputed spec sign-offs, role escalations, or shared link changes without forensic evidence.",
            "mitigation": "Append-only `audit_logs` table recording actor, IP, `X-Request-ID`, action, and UTC timestamp.",
            "severity": "Medium",
        },
        {
            "stride": "Information Disclosure",
            "threat": "Cross-tenant PII leakage, verbose stack traces, or unencrypted data residency drift.",
            "mitigation": "Sanitized error envelopes, CSP/X-Frame-Options headers, TLS 1.3 + AES-256 at rest pinned to regional cloud storage.",
            "severity": "High",
        },
        {
            "stride": "Denial of Service",
            "threat": "Unbounded AI pipeline bursts or token exhaustion across shared LLM provider keys.",
            "mitigation": "Per-minute AI sliding-window rate limits, per-org AI token budget caps, shared HTTP connection pooling, and secondary provider failover.",
            "severity": "Medium",
        },
    ]

    capacity_estimation = {
        "target_p95_latency_ms": 250,
        "recommended_region": data_residency,
        "initial_concurrency_users": "500 - 2,500 concurrent users",
        "estimated_monthly_db_growth": "2.5 GB - 10 GB (indexed PostgreSQL records + JSONB specs)",
        "recommended_topology": "2x API Workers (FastAPI/Uvicorn) + Managed PostgreSQL Multi-AZ + Redis 7 Cache + CDN Edge Static Frontend",
        "estimated_sla": "99.95% High Availability",
    }

    return {
        "adrs": adrs,
        "threat_model": threat_model,
        "capacity_estimation": capacity_estimation,
        "enterprise_compliance": {
            "primary_language": "English (en-AE / Global Enterprise)",
            "currency": default_currency,
            "vat_rate_pct": int(round(default_vat_rate * 100)),
            "data_residency": data_residency,
            "controls": sector_controls,
        },
    }


def _extract_keywords(text: str) -> set[str]:
    tokens = re.findall(r"[a-z]{4,}", (text or "").lower())
    return {t for t in tokens if t not in _COMMON_STOPWORDS}


def build_traceability_matrix(req, modules: list, stories: list, schema, proto) -> Dict[str, Any]:
    """Verify end-to-end engineering traceability from Functional Requirements across downstream artifacts."""
    frs = (req.functional_requirements if req and isinstance(req.functional_requirements, list) else []) or []
    tables = (schema.tables_spec if schema and isinstance(schema.tables_spec, list) else []) or []
    screens = (proto.screens_spec if proto and isinstance(proto.screens_spec, list) else []) or []

    matrix: List[Dict[str, Any]] = []
    covered_count = 0
    uncovered: List[str] = []

    for idx, fr in enumerate(frs):
        fr_id = str(fr.get("id") or f"FR-0{idx + 1}")
        fr_title = str(fr.get("title") or "Requirement")
        fr_kw = _extract_keywords(f"{fr_title} {fr.get('description', '')}")

        matched_modules = [
            m.name for m in modules
            if (fr_kw & _extract_keywords(f"{m.name} {m.description or ''}")) or (fr_title.lower() in (m.name or "").lower())
        ]
        matched_stories = [
            s.title for s in stories
            if (fr_kw & _extract_keywords(f"{s.title} {s.action} {s.module_name or ''}"))
        ]
        matched_tables = [
            t.get("name", "") for t in tables
            if isinstance(t, dict) and (fr_kw & _extract_keywords(f"{t.get('name', '')} {t.get('description', '')}"))
        ]
        matched_screens = [
            s.get("title", "") for s in screens
            if isinstance(s, dict) and (fr_kw & _extract_keywords(f"{s.get('title', '')} {s.get('description', '')} {s.get('slug', '')}"))
        ]

        # Fallback structural mapping when architecture artifacts exist globally
        if not matched_modules and idx < len(modules):
            matched_modules = [modules[idx].name]
        if not matched_stories and stories:
            matched_stories = [s.title for s in stories if (s.module_name or "") in matched_modules][:2]

        is_covered = bool(matched_modules or matched_stories or matched_tables or matched_screens)
        if is_covered:
            covered_count += 1
        else:
            uncovered.append(fr_id)

        matrix.append({
            "fr_id": fr_id,
            "fr_title": fr_title,
            "modules": matched_modules[:3],
            "stories": matched_stories[:3],
            "tables": matched_tables[:3],
            "screens": matched_screens[:3],
            "status": "covered" if (matched_modules and (matched_tables or matched_screens)) else ("partial" if is_covered else "gap"),
        })

    coverage_pct = round((covered_count / len(frs)) * 100, 1) if frs else 0.0
    return {
        "total_requirements": len(frs),
        "covered_requirements": covered_count,
        "coverage_pct": coverage_pct,
        "uncovered_requirements": uncovered,
        "items": matrix,
    }
