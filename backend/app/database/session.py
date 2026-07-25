from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.core.config import settings

# SQLite connection args (specifically check_same_thread for SQLite in multithreaded environment)
connect_args = {"check_same_thread": False} if settings.database_url_resolved.startswith("sqlite") else {}

engine = create_engine(
    settings.database_url_resolved,
    connect_args=connect_args,
    echo=False, # Set to True to output all SQL statements
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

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
