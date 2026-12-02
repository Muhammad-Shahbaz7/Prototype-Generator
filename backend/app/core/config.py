from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional, List
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DEFAULT_INSECURE_SECRET = "temporary-secret-key-change-in-production-super-secret"

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI Requirements-to-Prototype Generator"
    BRAND_NAME: str = "ProtoGen"
    BRAND_TAGLINE: str = "Enterprise Requirements-to-Prototype Engine"
    BRAND_ACCENT_HEX: str = "#4f46e5"
    DEFAULT_CURRENCY: str = "AED"
    DEFAULT_VAT_RATE: float = 0.05
    DEFAULT_LOCALE: str = "en-AE"
    DATA_RESIDENCY_REGION: str = "me-central-1 (UAE)"
    COMPLIANCE_PROFILE: str = "UAE_ENTERPRISE"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = "development"  # "development" or "production"
    SECRET_KEY: str = DEFAULT_INSECURE_SECRET
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 day
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    PASSWORD_RESET_EXPIRE_MINUTES: int = 30
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"
    RATE_LIMIT_ENABLED: bool = True
    AUTH_RATE_LIMIT_PER_MINUTE: int = 30
    AI_RATE_LIMIT_PER_MINUTE: int = 20
    PUBLIC_RATE_LIMIT_PER_MINUTE: int = 15
    MAX_FAILED_LOGIN_ATTEMPTS: int = 5
    LOGIN_LOCKOUT_SECONDS: int = 300
    REDIS_URL: Optional[str] = None

    # SMTP Email Dispatch
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM_EMAIL: str = "noreply@protogen.local"
    SMTP_USE_TLS: bool = True

    # Database
    DATABASE_URL: str = "postgresql://postgres:postgrespassword@localhost:5432/prototype_generator"
    ALLOW_SQLITE_FALLBACK: bool = True

    # AI Configuration
    GEMINI_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    AI_PROVIDER: str = "mock"  # "mock", "gemini", or "openai"
    AI_FALLBACK_PROVIDER: Optional[str] = None
    AI_MODEL_NAME: str = "gemini-1.5-flash"
    PROJECT_AI_TOKEN_BUDGET: int = 0  # 0 = unlimited

    # File uploads
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    EXPORT_DIR: Path = BASE_DIR / "exports"

    @property
    def cors_origins_list(self) -> List[str]:
        origins = [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]
        return origins or ["http://localhost:5173"]

    def validate_production_readiness(self) -> List[str]:
        """Return blocking configuration errors for production deployments."""
        errors: List[str] = []
        if self.SECRET_KEY == DEFAULT_INSECURE_SECRET or len(self.SECRET_KEY or "") < 32:
            errors.append("SECRET_KEY must be a unique random string of at least 32 characters.")
        if self.ALLOW_SQLITE_FALLBACK:
            errors.append("ALLOW_SQLITE_FALLBACK must be False in production.")
        if not (self.DATABASE_URL or "").startswith(("postgresql://", "postgresql+psycopg2://")):
            errors.append("DATABASE_URL must point to PostgreSQL in production.")
        if not (self.REDIS_URL or "").startswith(("redis://", "rediss://")):
            errors.append("REDIS_URL should be configured for multi-worker Redis rate/revocation coordination.")
        return errors

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()

if settings.ENVIRONMENT.lower() == "production" and settings.SECRET_KEY == DEFAULT_INSECURE_SECRET:
    raise RuntimeError("SECRET_KEY must be set to a secure random value in production.")

# Ensure storage directories exist
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.EXPORT_DIR.mkdir(parents=True, exist_ok=True)
