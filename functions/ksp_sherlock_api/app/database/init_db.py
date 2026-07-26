import logging
from app.database.session import engine, SessionLocal
from app.models import Base
from app.seed.seed_data import seed_database
from app.core.logging import setup_logging

logger = logging.getLogger("app.db_init")

def init_db() -> None:
    """Initialize the database by dropping existing tables, creating new ones, and seeding data."""
    setup_logging()
    logger.info("Initializing database...")
    
    # Drop all tables
    logger.info("Dropping all existing tables...")
    Base.metadata.drop_all(bind=engine)
    
    # Create all tables
    logger.info("Creating all tables based on SQLAlchemy models...")
    Base.metadata.create_all(bind=engine)
    
    # Run the seed script
    logger.info("Seeding database with synthetic Karnataka police data...")
    db = SessionLocal()
    try:
        seed_database(db)
        logger.info("Database initialized and seeded successfully!")
    except Exception as e:
        logger.error(f"Error during database initialization/seeding: {e}")
        db.rollback()
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
