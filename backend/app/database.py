from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
import os

# SQLite database path
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./taskflow.db")

# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Session:
    """
    Dependency for FastAPI to inject database session into route handlers.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Create all tables in the database.
    """
    from app.models import Base
    Base.metadata.create_all(bind=engine)