from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.core.config import settings
from backend.app.api.v1.api import api_router
from backend.app.core.database import Base, engine, run_auto_migrations
import backend.app.models  # Ensure all models are registered

# Create tables if not existing
try:
    Base.metadata.create_all(bind=engine)
    run_auto_migrations(engine)
    print("Database tables initialized successfully!")
except Exception as e:
    print(f"Database connection note: {e}")

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend API for AI Requirements-to-Prototype Generator",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
def root():
    return {
        "message": f"Welcome to {settings.PROJECT_NAME} API",
        "docs": f"{settings.API_V1_STR}/docs",
        "health": f"{settings.API_V1_STR}/health"
    }
