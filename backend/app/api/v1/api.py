from fastapi import APIRouter
from backend.app.api.v1.endpoints import auth, projects, requirements, generator, exports

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication & Users"])
api_router.include_router(projects.router, prefix="/projects", tags=["Project Management"])
api_router.include_router(requirements.router, prefix="/requirements", tags=["Requirements & Ingestion"])
api_router.include_router(generator.router, prefix="/projects", tags=["AI Generation & Prototypes"])
api_router.include_router(exports.router, prefix="/projects", tags=["Exports & Documentation"])

@api_router.get("/health", tags=["System"])
def health_check():
    return {
        "status": "healthy",
        "service": "AI Requirements-to-Prototype Generator API",
        "version": "1.0.0"
    }
