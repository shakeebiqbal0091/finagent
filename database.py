from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel  # pyright: ignore[reportMissingImports]
from .models import Transaction, Budget, SavingsGoal, Conversation

# Database URL - SQLite for development
DATABASE_URL = "sqlite:///./finagent.db"

# Create sync engine
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Create session class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """Database session generator"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    """Create all database tables"""
    SQLModel.metadata.create_all(engine)


def init_db():
    """Initialize the database with tables"""
    create_tables()