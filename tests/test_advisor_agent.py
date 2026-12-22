import pytest  # pyright: ignore[reportMissingImports]
from datetime import datetime, timedelta
from agents.advisor_agent import AdvisorAgent
from models.database import Transaction, Budget, SavingsGoal
from database import get_db


class TestAdvisorAgent:
    """Test cases for AdvisorAgent"""

    @pytest.fixture
    def advisor_agent(self):
        """Fixture for AdvisorAgent"""
        return AdvisorAgent()

    @pytest.fixture
    def test_transactions(self):
        """Fixture for test transactions"""
        now = datetime.utcnow()
        return [
            Transaction(
                user_id="test_user",
                amount=8000.0,
                currency="PKR",
                category="food",
                description="Groceries and dining",
                date=now - timedelta(days=5)
            ),
            Transaction(
                user_id="test_user",
                amount=4000.0,
                currency="PKR",
                category="transport",
                description="Fuel and commuting",
                date=now - timedelta(days=3)
            ),
            Transaction(
                user_id="test_user",
                amount=15000.0,
                currency="PKR",
                category="rent",
                description="House rent",
                date=now - timedelta(days=10)
            ),
            Transaction(
                user_id="test_user",
                amount=3000.0,
                currency="PKR",
                category="entertainment",
                description="Movies and streaming",
                date=now - timedelta(days=2)
            )
        ]

    @pytest.fixture
    def test_budgets(self):
        """Fixture for test budgets"""
        return [
            Budget(
                user_id="test_user",
                category="food",
                monthly_limit=10000.0
            ),
            Budget(
                user_id="test_user",
                category="transport",
                monthly_limit=5000.0
            ),
            Budget(
                user_id="test_user",
                category="rent",
                monthly_limit=15000.0
            ),
            Budget(
                user_id="test_user",
                category="entertainment",
                monthly_limit=4000.0
            )
        ]

    @pytest.fixture
    def test_goal(self):
        """Fixture for test savings goal"""
        return SavingsGoal(
            user_id="test_user",
            goal_name="Emergency Fund",
            target_amount=50000.0,
            saved_amount=12000.0,
            deadline=datetime.utcnow() + timedelta(days=90)
        )

    def test_analyze_spending_patterns_with_data(self, db_session, advisor_agent, test_transactions, test_budgets):
        """Test analyzing spending patterns with data"""
        # Add test data to database
        for txn in test_transactions:
            db_session.add(txn)
        for budget in test_budgets:
            db_session.add(budget)
        db_session.commit()

        result = advisor_agent.analyze_spending_patterns("test_user")

        assert result["success"] is True
        assert result["total_spent"] == 30000.0
        assert result["num_transactions"] == 4
        assert "category_analysis" in result

        # Check category analysis
        analysis = result["category_analysis"]
        assert "food" in analysis
        assert "transport" in analysis
        assert "rent" in analysis
        assert "entertainment" in analysis

        # Check percentages
        food_analysis = analysis["food"]
        assert food_analysis["spent"] == 8000.0
        assert food_analysis["percentage_of_total"] == pytest.approx(26.67, abs=0.1)
        assert food_analysis["budget_limit"] == 10000.0
        assert food_analysis["percentage_of_budget"] == pytest.approx(80.0, abs=0.1)
        assert food_analysis["status"] == "under"

    def test_analyze_spending_patterns_with_no_data(self, advisor_agent):
        """Test analyzing spending patterns with no data"""
        result = advisor_agent.analyze_spending_patterns("test_user")

        assert result["success"] is False
        assert "not enough transaction data" in result["message"].lower()
        assert result["analysis"] is None

    def test_provide_budget_advice_with_data(self, db_session, advisor_agent, test_transactions, test_budgets):
        """Test providing budget advice with data"""
        # Add test data to database
        for txn in test_transactions:
            db_session.add(txn)
        for budget in test_budgets:
            db_session.add(budget)
        db_session.commit()

        result = advisor_agent.provide_budget_advice("test_user")

        assert result["success"] is True
        assert "advice" in result
        assert "analysis" in result

        advice = result["advice"]
        assert len(advice) > 0
        assert "overspending" not in advice[0].lower()  # Should not be overspending in this test case

    def test_provide_budget_advice_with_no_data(self, advisor_agent):
        """Test providing budget advice with no data"""
        result = advisor_agent.provide_budget_advice("test_user")

        assert result["success"] is False
        assert "not enough transaction data" in result["message"].lower()

    def test_answer_finance_question(self, advisor_agent):
        """Test answering finance questions"""
        question = "How can I save more money as a student?"
        result = advisor_agent.answer_finance_question("test_user", question)

        assert result["success"] is True
        assert "answer" in result
        assert "tips" in result
        assert len(result["tips"]) > 0

        # Check for halal finance tips
        tips = result["tips"]
        assert "halal investment" in " ".join(tips).lower()
        assert "emergency fund" in " ".join(tips).lower()
        assert "interest-based debt" in " ".join(tips).lower()

    def test_get_savings_goal_with_goal(self, db_session, advisor_agent, test_goal):
        """Test getting savings goal with existing goal"""
        db_session.add(test_goal)
        db_session.commit()

        result = advisor_agent.get_savings_goal("test_user")

        assert result is not None
        assert result["goal_name"] == "Emergency Fund"
        assert result["target_amount"] == 50000.0
        assert result["saved_amount"] == 12000.0
        assert result["progress"] == pytest.approx(24.0, abs=0.1)

    def test_get_savings_goal_with_no_goal(self, advisor_agent):
        """Test getting savings goal with no goal"""
        result = advisor_agent.get_savings_goal("test_user")

        assert result is None

    def test_analyze_spending_patterns_with_edge_cases(self, db_session, advisor_agent):
        """Test analyzing spending patterns with edge cases"""
        # Test with zero total spent
        now = datetime.utcnow()
        zero_transactions = [
            Transaction(
                user_id="test_user",
                amount=0.0,
                currency="PKR",
                category="food",
                description="Free meal",
                date=now
            )
        ]

        for txn in zero_transactions:
            db_session.add(txn)
        db_session.commit()

        result = advisor_agent.analyze_spending_patterns("test_user")

        assert result["success"] is True
        assert result["total_spent"] == 0.0
        assert result["num_transactions"] == 1

        # Test with very large amounts
        large_transactions = [
            Transaction(
                user_id="test_user",
                amount=1000000.0,
                currency="PKR",
                category="rent",
                description="Luxury apartment",
                date=now
            )
        ]

        db_session.query(Transaction).delete()
        for txn in large_transactions:
            db_session.add(txn)
        db_session.commit()

        result = advisor_agent.analyze_spending_patterns("test_user")

        assert result["success"] is True
        assert result["total_spent"] == 1000000.0

    def test_provide_budget_advice_with_overspending(self, db_session, advisor_agent, test_transactions, test_budgets):
        """Test providing budget advice with overspending"""
        # Modify test data to create overspending
        test_transactions[0].amount = 12000.0  # Overspend on food
        test_transactions[3].amount = 5000.0   # Overspend on entertainment

        for txn in test_transactions:
            db_session.add(txn)
        for budget in test_budgets:
            db_session.add(budget)
        db_session.commit()

        result = advisor_agent.provide_budget_advice("test_user")

        assert result["success"] is True
        advice = result["advice"]

        # Should suggest reducing expenses in overspending categories
        assert any("overspending" in advice_text.lower() for advice_text in advice)
        assert any("food" in advice_text.lower() for advice_text in advice)
        assert any("entertainment" in advice_text.lower() for advice_text in advice)

        # Should include halal finance tips
        assert any("halal investment" in advice_text.lower() for advice_text in advice)
        assert any("emergency fund" in advice_text.lower() for advice_text in advice)