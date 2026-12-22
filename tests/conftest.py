import pytest  # pyright: ignore[reportMissingImports]
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models.database
from database import get_db

# Test database URL
TEST_DATABASE_URL = "sqlite:///./test_finagent.db"

# Create a test engine
engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create all tables for testing
SQLModel.metadata.create_all(bind=engine, checkfirst=True)

# Override the get_db dependency for testing
def override_get_db():
    """Override the get_db function for testing"""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

# Pytest fixture for database session
@pytest.fixture
def db_session():
    """Database session fixture"""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.rollback()
        db.close()

# Pytest fixture for test client
@pytest.fixture
def test_client():
    """Test client fixture"""
    from fastapi.testclient import TestClient  # pyright: ignore[reportMissingImports]
    from main import app

    with TestClient(app) as client:
        yield client

# Pytest fixture for test data
@pytest.fixture
def test_data():
    """Test data fixture"""
    return {
        "user_id": "test_user",
        "test_transaction": {
            "amount": 500.0,
            "currency": "PKR",
            "category": "food",
            "description": "Test lunch",
            "date": "2024-03-10T12:00:00"
        },
        "test_budget": {
            "category": "food",
            "monthly_limit": 10000.0
        },
        "test_goal": {
            "goal_name": "Test Goal",
            "target_amount": 50000.0,
            "saved_amount": 10000.0
        }
    }