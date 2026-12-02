import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from backend.app.core.config import settings
from backend.app.core.middleware import (
    RateLimitMiddleware,
    RequestObservabilityMiddleware,
    SlidingWindowRateLimiter,
)
from backend.app.api.v1.api import api_router
from backend.app.core.database import Base, engine, run_auto_migrations
from backend.app.services.ai.client import close_shared_http_client
import backend.app.models  # Ensure all models are registered

logger = logging.getLogger("protogen.app")

# Create tables if not existing
try:
    Base.metadata.create_all(bind=engine)
    run_auto_migrations(engine)
    logger.info("Database tables initialized successfully.")
except Exception as e:
    logger.warning("Database initialization note: %s", e)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    yield
    await close_shared_http_client()


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend API for AI Requirements-to-Prototype Generator",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
    lifespan=lifespan,
)

# Observability & Rate Limiting
rate_limiter = SlidingWindowRateLimiter(window_seconds=60)
app.add_middleware(
    RateLimitMiddleware,
    limiter=rate_limiter,
    auth_limit=settings.AUTH_RATE_LIMIT_PER_MINUTE,
    ai_limit=settings.AI_RATE_LIMIT_PER_MINUTE,
    public_limit=settings.PUBLIC_RATE_LIMIT_PER_MINUTE,
    enabled=settings.RATE_LIMIT_ENABLED,
)
app.add_middleware(RequestObservabilityMiddleware)

# CORS configuration
allowed_origins = settings.cors_origins_list
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials="*" not in allowed_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    req_id = getattr(request.state, "request_id", "unknown")
    logger.exception("Unhandled error [%s] on %s %s", req_id, request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "request_id": req_id},
    )

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
def root():
    return {
        "message": f"Welcome to {settings.PROJECT_NAME} API",
        "docs": f"{settings.API_V1_STR}/docs",
        "health": f"{settings.API_V1_STR}/health"
    }
