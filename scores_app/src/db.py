from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from .config import get_database_url
from .models.score import Base

_engine = None
SessionLocal = None


def get_engine():
    global _engine, SessionLocal

    if _engine is None:
        url = get_database_url()

        connect_args = {}
        if url.startswith("sqlite"):
            connect_args = {"check_same_thread": False}

        _engine = create_engine(url, connect_args=connect_args)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)

    return _engine


def reset_engine():
    global _engine, SessionLocal
    _engine = None
    SessionLocal = None


def init_db():
    engine = get_engine()
    Base.metadata.create_all(bind=engine)


def get_session_factory():
    """Ensure the engine is initialized and return the session factory.

    This avoids creating an engine at import time in other modules;
    callers should use this to obtain the `sessionmaker`.
    """
    # Ensure engine and SessionLocal are initialized
    get_engine()
    return SessionLocal
