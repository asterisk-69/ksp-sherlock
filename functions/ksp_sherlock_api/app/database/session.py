from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.core.config import settings

# SQLite connection args (specifically check_same_thread for SQLite in multithreaded environment)
connect_args = {"check_same_thread": False} if settings.database_url_resolved.startswith("sqlite") else {}

_engine = None
_SessionLocal = None

def get_engine():
    global _engine
    if _engine is None:
        _engine = create_engine(
            settings.database_url_resolved,
            connect_args=connect_args,
            echo=False, # Set to True to output all SQL statements
        )
    return _engine

def get_session_local():
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=get_engine()
        )
    return _SessionLocal

class SessionLocalProxy:
    def __call__(self, *args, **kwargs):
        return get_session_local()(*args, **kwargs)

class EngineProxy:
    def __getattr__(self, name):
        return getattr(get_engine(), name)
        
    def __str__(self):
        return str(get_engine())
        
    def __repr__(self):
        return repr(get_engine())

# Exposed constants used by app components, now acting as lazy proxies
engine = EngineProxy()
SessionLocal = SessionLocalProxy()

def get_db() -> Generator:
    """
    Dependency generator that creates a database session and closes it
    after the request is finished.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
