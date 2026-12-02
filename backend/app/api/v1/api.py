from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse, PlainTextResponse
from sqlalchemy import text
from sqlalchemy.orm import Session
from backend.app.core.config import settings
from backend.app.core.database import get_db
from backend.app.core.middleware import metrics_collector
from backend.app.api.v1.endpoints import auth, projects, requirements, generator, exports, public, orgs

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication & Users"])
api_router.include_router(orgs.router, prefix="/orgs", tags=["Organizations & Workspaces"])
api_router.include_router(projects.router, prefix="/projects", tags=["Project Management"])
api_router.include_router(requirements.router, prefix="/requirements", tags=["Requirements & Ingestion"])
api_router.include_router(generator.router, prefix="/projects", tags=["AI Generation & Prototypes"])
api_router.include_router(exports.router, prefix="/projects", tags=["Exports & Documentation"])
api_router.include_router(public.router, prefix="/public", tags=["Public Prototype Sharing"])

@api_router.get("/health", tags=["System"])
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {
            "status": "healthy",
            "database": "connected",
            "service": "AI Requirements-to-Prototype Generator API",
            "version": "1.0.0"
        }
    except Exception:
        return JSONResponse(
            status_code=503,
            content={
                "status": "degraded",
                "database": "unreachable",
                "service": "AI Requirements-to-Prototype Generator API",
                "version": "1.0.0"
            },
        )


@api_router.get("/metrics", tags=["System"])
def get_system_metrics():
    """Return runtime HTTP request and rate-limiter telemetry."""
    return metrics_collector.snapshot()


@api_router.get("/metrics/prometheus", tags=["System"], response_class=PlainTextResponse)
def get_prometheus_metrics():
    """Return Prometheus text-format runtime HTTP telemetry."""
    return PlainTextResponse(
        content=metrics_collector.prometheus_text(),
        media_type="text/plain; version=0.0.4; charset=utf-8",
    )


@api_router.get("/system/config", tags=["System"])
def get_runtime_config():
    """Return non-secret runtime platform branding, locale defaults, and starter templates."""
    return {
        "project_name": settings.PROJECT_NAME,
        "brand_name": settings.BRAND_NAME,
        "brand_tagline": settings.BRAND_TAGLINE,
        "brand_accent_hex": settings.BRAND_ACCENT_HEX,
        "environment": settings.ENVIRONMENT,
        "default_locale": settings.DEFAULT_LOCALE,
        "default_currency": settings.DEFAULT_CURRENCY,
        "default_vat_rate": settings.DEFAULT_VAT_RATE,
        "data_residency_region": settings.DATA_RESIDENCY_REGION,
        "compliance_profile": settings.COMPLIANCE_PROFILE,
        "starter_templates": [
            {
                "name": "UAE Real Estate & Escrow Management Platform",
                "category": "PropTech & Real Estate",
                "description": "Multi-tenant property leasing, RERA/Ejari contract lifecycle, AED invoicing with 5% FTA VAT, and owner portal.",
            },
            {
                "name": "Enterprise Fleet & Logistics Command Portal",
                "category": "Logistics & Supply Chain",
                "description": "Multi-region fleet dispatch, GPS telemetry, automated invoicing, and SLA audit workflows.",
            },
        ],
    }
