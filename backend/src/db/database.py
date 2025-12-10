from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

# ============ DATABASE SETUP ============
DATABASE_URL = "sqlite:///./rag_copilot.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False  # Set to True for SQL debugging
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# ============ DATABASE FUNCTIONS ============
def get_db():
    """
    Get database session (dependency injection)
    Use with: db = Depends(get_db)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize all database tables.
    Call this on application startup.
    """
    Base.metadata.create_all(bind=engine)
    