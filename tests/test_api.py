import pytest  # pyright: ignore[reportMissingImports]
from fastapi.testclient import TestClient  # pyright: ignore[reportMissingImports]
from datetime import datetime, timedelta
from models.database import Transaction, Budget, SavingsGoal
from database import get_db


class TestAPI:
    """Test cases for FastAPI endpoints"""

    @pytest.fixture
    def test_client(self):
        """Test client fixture"""
        from main import app
        return TestClient(app)

    @pytest.fixture
    def test_data(self):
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

    def test_health_check(self, test_client):
        """Test health check endpoint"""
        response = test_client.get("/health")

        assert response.status_code == 200
        assert response.json() == {"status": "healthy", "service": "FinAgent"}

    def test_create_transaction_success(self, test_client, test_data):
        """Test creating transaction successfully"""
        response = test_client.post("/transactions", json={
            "user_id": test_data["user_id"],
            "amount": test_data["test_transaction"]["amount"],
            "currency": test_data["test_transaction"]["currency"],
            "category": test_data["test_transaction"]["category"],
            "description": test_data["test_transaction"]["description"],
            "date": test_data["test_transaction"]["date"]
        })

        assert response.status_code == 201
        data = response.json()
        assert data["message"] == "Transaction created successfully"
        assert "transaction" in data
        assert data["transaction"]["amount"] == test_data["test_transaction"]["amount"]
        assert data["transaction"]["category"] == test_data["test_transaction"]["category"]
        assert data["transaction"]["description"] == test_data["test_transaction"]["description"]

    def test_create_transaction_missing_fields(self, test_client, test_data):
        """Test creating transaction with missing fields"""
        response = test_client.post("/transactions", json={
            "user_id": test_data["user_id"],
            "amount": test_data["test_transaction"]["amount"],
            "category": test_data["test_transaction"]["category"]
            # Missing description and date
        })

        assert response.status_code == 422  # Unprocessable Entity

    def test_get_transactions_success(self, test_client, test_data):
        """Test getting transactions successfully"""
        # First create a transaction
        create_response = test_client.post("/transactions", json={
            "user_id": test_data["user_id"],
            "amount": test_data["test_transaction"]["amount"],
            "currency": test_data["test_transaction"]["currency"],
            "category": test_data["test_transaction"]["category"],
            "description": test_data["test_transaction"]["description"],
            "date": test_data["test_transaction"]["date"]
        })

        assert create_response.status_code == 201

        # Then get the transactions
        get_response = test_client.get(f"/transactions/{test_data['user_id']}")

        assert get_response.status_code == 200
        data = get_response.json()
        assert "transactions" in data
        assert len(data["transactions"]) >= 1
        assert data["transactions"][0]["amount"] == test_data["test_transaction"]["amount"]
        assert data["transactions"][0]["category"] == test_data["test_transaction"]["category"]

    def test_get_transactions_for_nonexistent_user(self, test_client):
        """Test getting transactions for nonexistent user"""
        response = test_client.get("/transactions/nonexistent_user")

        assert response.status_code == 200
        data = response.json()
        assert "transactions" in data
        assert len(data["transactions"]) == 0

    def test_create_budget_success(self, test_client, test_data):
        """Test creating budget successfully"""
        response = test_client.post("/budget", json={
            "user_id": test_data["user_id"],
            "category": test_data["test_budget"]["category"],
            "monthly_limit": test_data["test_budget"]["monthly_limit"]
        })

        assert response.status_code == 201
        data = response.json()
        assert data["message"] == "Budget created successfully"
        assert "budget" in data
        assert data["budget"]["category"] == test_data["test_budget"]["category"]
        assert data["budget"]["monthly_limit"] == test_data["test_budget"]["monthly_limit"]

    def test_create_budget_missing_fields(self, test_client, test_data):
        """Test creating budget with missing fields"""
        response = test_client.post("/budget", json={
            "user_id": test_data["user_id"],
            "category": test_data["test_budget"]["category"]
            # Missing monthly_limit
        })

        assert response.status_code == 422

    def test_get_budgets_success(self, test_client, test_data):
        """Test getting budgets successfully"""
        # First create a budget
        create_response = test_client.post("/budget", json={
            "user_id": test_data["user_id"],
            "category": test_data["test_budget"]["category"],
            "monthly_limit": test_data["test_budget"]["monthly_limit"]
        })

        assert create_response.status_code == 201

        # Then get the budgets
        get_response = test_client.get(f"/budget/{test_data['user_id']}")

        assert get_response.status_code == 200
        data = get_response.json()
        assert "budgets" in data
        assert len(data["budgets"]) >= 1
        assert data["budgets"][0]["category"] == test_data["test_budget"]["category"]
        assert data["budgets"][0]["monthly_limit"] == test_data["test_budget"]["monthly_limit"]

    def test_get_budgets_for_nonexistent_user(self, test_client):
        """Test getting budgets for nonexistent user"""
        response = test_client.get("/budget/nonexistent_user")

        assert response.status_code == 200
        data = response.json()
        assert "budgets" in data
        assert len(data["budgets"]) == 0

    def test_create_goal_success(self, test_client, test_data):
        """Test creating savings goal successfully"""
        response = test_client.post("/goals", json={
            "user_id": test_data["user_id"],
            "goal_name": test_data["test_goal"]["goal_name"],
            "target_amount": test_data["test_goal"]["target_amount"],
            "saved_amount": test_data["test_goal"]["saved_amount"]
        })

        assert response.status_code == 201
        data = response.json()
        assert data["message"] == "Savings goal created successfully"
        assert "goal" in data
        assert data["goal"]["goal_name"] == test_data["test_goal"]["goal_name"]
        assert data["goal"]["target_amount"] == test_data["test_goal"]["target_amount"]
        assert data["goal"]["saved_amount"] == test_data["test_goal"]["saved_amount"]

    def test_create_goal_missing_fields(self, test_client, test_data):
        """Test creating goal with missing fields"""
        response = test_client.post("/goals", json={
            "user_id": test_data["user_id"],
            "goal_name": test_data["test_goal"]["goal_name"]
            # Missing target_amount and saved_amount
        })

        assert response.status_code == 422

    def test_get_goals_success(self, test_client, test_data):
        """Test getting savings goals successfully"""
        # First create a goal
        create_response = test_client.post("/goals", json={
            "user_id": test_data["user_id"],
            "goal_name": test_data["test_goal"]["goal_name"],
            "target_amount": test_data["test_goal"]["target_amount"],
            "saved_amount": test_data["test_goal"]["saved_amount"]
        })

        assert create_response.status_code == 201

        # Then get the goals
        get_response = test_client.get(f"/goals/{test_data['user_id']}")

        assert get_response.status_code == 200
        data = get_response.json()
        assert "goals" in data
        assert len(data["goals"]) >= 1
        assert data["goals"][0]["goal_name"] == test_data["test_goal"]["goal_name"]
        assert data["goals"][0]["target_amount"] == test_data["test_goal"]["target_amount"]

    def test_get_goals_for_nonexistent_user(self, test_client):
        """Test getting goals for nonexistent user"""
        response = test_client.get("/goals/nonexistent_user")

        assert response.status_code == 200
        data = response.json()
        assert "goals" in data
        assert len(data["goals"]) == 0

    def test_chat_endpoint_placeholder(self, test_client):
        """Test chat endpoint placeholder"""
        response = test_client.post("/chat", json={
            "user_id": "test_user",
            "message": "I spent 500 PKR on lunch today"
        })

        assert response.status_code == 200
        data = response.json()
        assert "response" in data
        assert "agent" in data
        assert data["agent"] == "orchestrator"

    def test_csv_import_endpoint_placeholder(self, test_client):
        """Test CSV import endpoint placeholder"""
        response = test_client.post("/import/csv")

        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "agent" in data
        assert data["agent"] == "csv_importer"

    def test_get_report_endpoint_placeholder(self, test_client):
        """Test report endpoint placeholder"""
        response = test_client.get("/report/test_user")

        assert response.status_code == 200
        data = response.json()
        assert "report" in data
        assert "agent" in data
        assert data["agent"] == "report"