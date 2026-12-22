import pytest  # pyright: ignore[reportMissingImports]
from datetime import datetime
from agents.expense_agent import ExpenseAgent
from models.database import Transaction
from database import get_db


class TestExpenseAgent:
    """Test cases for ExpenseAgent"""

    @pytest.fixture
    def expense_agent(self):
        """Fixture for ExpenseAgent"""
        return ExpenseAgent()

    @pytest.fixture
    def test_transaction_data(self):
        """Fixture for test transaction data"""
        return {
            "user_id": "test_user",
            "message": "I spent 500 PKR on lunch today",
            "expected": {
                "amount": 500.0,
                "category": "food",
                "description": "lunch",
                "currency": "PKR"
            }
        }

    def test_parse_expense_message_with_amount_and_category(self, expense_agent, test_transaction_data):
        """Test parsing expense message with amount and category"""
        amount, category, description = expense_agent.parse_expense_message(test_transaction_data["message"])

        assert amount == test_transaction_data["expected"]["amount"]
        assert category == test_transaction_data["expected"]["category"]
        assert test_transaction_data["expected"]["description"].lower() in description.lower()

    def test_parse_expense_message_with_currency(self, expense_agent):
        """Test parsing expense message with USD currency"""
        message = "I spent $20 on books yesterday"
        amount, category, description = expense_agent.parse_expense_message(message)

        assert amount == 20.0
        assert category == "education"
        assert "books" in description.lower()

    def test_parse_expense_message_with_date(self, expense_agent):
        """Test parsing expense message with specific date"""
        message = "I spent 1000 PKR on rent on March 5"
        amount, category, description = expense_agent.parse_expense_message(message)

        assert amount == 1000.0
        assert category == "rent"
        assert "rent" in description.lower()

    def test_parse_expense_message_with_multiple_keywords(self, expense_agent):
        """Test parsing expense message with multiple category keywords"""
        message = "I spent 300 PKR on fuel for my car"
        amount, category, description = expense_agent.parse_expense_message(message)

        assert amount == 300.0
        assert category == "transport"
        assert "fuel" in description.lower()

    def test_parse_expense_message_with_vague_description(self, expense_agent):
        """Test parsing expense message with vague description"""
        message = "I spent 200 on something"
        amount, category, description = expense_agent.parse_expense_message(message)

        assert amount == 200.0
        assert category == "other"
        assert "something" in description.lower()

    def test_process_expense_success(self, db_session, expense_agent):
        """Test successful expense processing"""
        user_id = "test_user"
        message = "I spent 500 PKR on lunch today"

        result = expense_agent.process_expense(user_id, message)

        assert result["success"] is True
        assert result["transaction"]["amount"] == 500.0
        assert result["transaction"]["category"] == "food"
        assert "lunch" in result["transaction"]["description"].lower()

        # Verify transaction was saved to database
        transaction = db_session.query(Transaction).filter(
            Transaction.user_id == user_id,
            Transaction.amount == 500.0,
            Transaction.category == "food"
        ).first()

        assert transaction is not None
        assert transaction.description.lower() == "lunch"

    def test_process_expense_with_invalid_message(self, expense_agent):
        """Test expense processing with invalid message"""
        user_id = "test_user"
        message = "I spent something"

        with pytest.raises(ValueError, match="Could not extract amount from message"):
            expense_agent.process_expense(user_id, message)

    def test_process_expense_with_large_amount(self, db_session, expense_agent):
        """Test expense processing with large amount"""
        user_id = "test_user"
        message = "I spent 50000 PKR on laptop"

        result = expense_agent.process_expense(user_id, message)

        assert result["success"] is True
        assert result["transaction"]["amount"] == 50000.0
        assert result["transaction"]["category"] == "other"
        assert "laptop" in result["transaction"]["description"].lower()

    def test_process_expense_with_negative_amount(self, expense_agent):
        """Test expense processing with negative amount"""
        user_id = "test_user"
        message = "I spent -200 PKR on refund"

        result = expense_agent.process_expense(user_id, message)

        assert result["success"] is True
        assert result["transaction"]["amount"] == -200.0
        assert result["transaction"]["category"] == "other"
        assert "refund" in result["transaction"]["description"].lower()