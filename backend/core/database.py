"""Database engine and session (SQLAlchemy 2.0)."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.core.config import get_settings


def _database_url() -> str:
    settings = get_settings()
    if settings.db_url:
        return settings.db_url
    from backend.core import agno_bridge
    return agno_bridge.agent_module().DB_URL  # same database as your agents


engine = create_engine(_database_url(), pool_pre_ping=True, pool_size=10, max_overflow=20)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db():
    """FastAPI dependency: one database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
