import os
import re
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker
from backend.app.core.config import settings

logger = logging.getLogger(__name__)

# Absolute path for sqlite fallback in workspace root
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SQLITE_DB_FILE = os.path.join(ROOT_DIR, "app.db").replace(os.sep, "/")
SQLITE_URL = f"sqlite:///{SQLITE_DB_FILE}"

db_url = settings.DATABASE_URL or SQLITE_URL
if db_url.startswith("postgresql://"):
    db_url = db_url.replace("postgresql://", "postgresql+psycopg2://", 1)

can_fallback_to_sqlite = settings.ENVIRONMENT.lower() != "production" and settings.ALLOW_SQLITE_FALLBACK

if db_url.startswith("sqlite"):
    sqlite_target = db_url if db_url == "sqlite:///:memory:" else SQLITE_URL
    engine = create_engine(sqlite_target, connect_args={"check_same_thread": False}, echo=False)
else:
    try:
        engine = create_engine(db_url, connect_args={"connect_timeout": 3}, echo=False)
        with engine.connect() as conn:
            pass
        logger.info("Connected to Primary Database: %s", db_url.split('@')[-1] if '@' in db_url else db_url)
    except Exception as e:
        err_str = str(e).lower()
        if "does not exist" in err_str:
            try:
                # Auto-create the target database by connecting to default 'postgres' database
                default_db_url = db_url.rsplit('/', 1)[0] + '/postgres'
                temp_engine = create_engine(default_db_url, isolation_level="AUTOCOMMIT")
                target_db_name = db_url.rsplit('/', 1)[1].split('?')[0]
                if not re.match(r"^[A-Za-z0-9_]+$", target_db_name):
                    raise ValueError(f"Unsafe database name: {target_db_name}")
                with temp_engine.connect() as conn:
                    conn.execute(text(f'CREATE DATABASE "{target_db_name}"'))
                temp_engine.dispose()
                logger.info("Database '%s' automatically created in PostgreSQL.", target_db_name)
                engine = create_engine(db_url, connect_args={"connect_timeout": 3}, echo=False)
                with engine.connect() as conn:
                    pass
            except Exception as create_err:
                if not can_fallback_to_sqlite:
                    raise RuntimeError(f"Primary PostgreSQL database unreachable in production: {create_err}") from create_err
                logger.warning("Could not auto-create database (%s), falling back to SQLite.", create_err)
                engine = create_engine(SQLITE_URL, connect_args={"check_same_thread": False}, echo=False)
        else:
            if not can_fallback_to_sqlite:
                raise RuntimeError(f"Primary PostgreSQL database unreachable in production: {e}") from e
            logger.warning("Primary Database unreachable (%s), falling back to SQLite for local development.", e)
            engine = create_engine(SQLITE_URL, connect_args={"check_same_thread": False}, echo=False)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def run_auto_migrations(db_engine):
    """Safely adds missing columns to existing tables across SQLite and PostgreSQL."""
    try:
        with db_engine.connect() as conn:
            dialect = db_engine.dialect.name
            if dialect == "sqlite":
                tables = [t[0] for t in conn.execute(text("SELECT name FROM sqlite_master WHERE type='table'")).fetchall()]
                if "projects" in tables:
                    proj_cols = [r[1] for r in conn.execute(text("PRAGMA table_info(projects)")).fetchall()]
                    if "organization_id" not in proj_cols:
                        conn.execute(text("ALTER TABLE projects ADD COLUMN organization_id INTEGER"))
                    conn.commit()
                if "requirements" in tables:
                    columns = [r[1] for r in conn.execute(text("PRAGMA table_info(requirements)")).fetchall()]
                    if "implementation_guide" not in columns:
                        conn.execute(text("ALTER TABLE requirements ADD COLUMN implementation_guide JSON DEFAULT '{}'"))
                        conn.commit()
                        logger.info("Migrated SQLite schema: added implementation_guide to requirements.")
                if "prototypes" in tables:
                    proto_cols = [r[1] for r in conn.execute(text("PRAGMA table_info(prototypes)")).fetchall()]
                    if "share_token" not in proto_cols:
                        conn.execute(text("ALTER TABLE prototypes ADD COLUMN share_token VARCHAR(64)"))
                    if "share_enabled" not in proto_cols:
                        conn.execute(text("ALTER TABLE prototypes ADD COLUMN share_enabled BOOLEAN DEFAULT 0"))
                    conn.commit()
            elif dialect == "postgresql":
                conn.execute(text("ALTER TABLE projects ADD COLUMN IF NOT EXISTS organization_id INTEGER"))
                conn.execute(text("ALTER TABLE requirements ADD COLUMN IF NOT EXISTS implementation_guide JSONB DEFAULT '{}'::jsonb"))
                conn.execute(text("ALTER TABLE prototypes ADD COLUMN IF NOT EXISTS share_token VARCHAR(64)"))
                conn.execute(text("ALTER TABLE prototypes ADD COLUMN IF NOT EXISTS share_enabled BOOLEAN DEFAULT FALSE"))
                try:
                    conn.execute(text("ALTER TYPE projectstatus ADD VALUE IF NOT EXISTS 'prototype_ready'"))
                except Exception:
                    pass
                conn.commit()
                logger.info("Migrated PostgreSQL schema: verified implementation_guide in requirements.")
    except Exception as e:
        logger.warning(f"Auto-migration note: {e}")

