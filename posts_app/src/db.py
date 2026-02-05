from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from config import get_database_url


class Base(DeclarativeBase):
    """Base class for ORM models."""


_engine = None
_SessionLocal = None


def get_engine():
    """Create or return SQLAlchemy engine."""
    global _engine
    if _engine is None:
        _engine = create_engine(get_database_url())
    return _engine


def get_session_factory():
    """Create or return SQLAlchemy session factory."""
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(bind=get_engine(), autoflush=False)
    return _SessionLocal


def init_db():
    """Initialize database tables."""
    from adapters.sqlalchemy.post_repository_adapter import PostEntity  # noqa: WPS433

    Base.metadata.create_all(bind=get_engine())
    return PostEntity
