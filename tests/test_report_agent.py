import pytest  # pyright: ignore[reportMissingImports]
from datetime import datetime, timedelta
from agents.report_agent import ReportAgent
from models.database import Transaction
from database import get_db


class TestReportAgent:
    """Test cases for ReportAgent"""

    @pytest.fixture
    def report_agent(self):
        """Fixture for ReportAgent"""
        return ReportAgent()

    @pytest.fixture
    def test_transactions(self):
        """Fixture for test transactions"""
        now = datetime.utcnow()
        return [
            Transaction(
                user_id="test_user",
                amount=1000.0,
                currency="PKR",
                category="food",
                description="Lunch",
                date=now - timedelta(days=2)
            ),
            Transaction(
                user_id="test_user",
                amount=500.0,
                currency="PKR",
                category="transport",
                description="Fuel",
                date=now - timedelta(days=1)
            ),
            Transaction(
                user_id="test_user",
                amount=15000.0,
                currency="PKR",
                category="rent",
                description="House rent",
                date=now - timedelta(days=7)
            ),
            Transaction(
                user_id="test_user",
                amount=2000.0,
                currency="PKR",
                category="entertainment",
                description="Movie",
                date=now - timedelta(days=3)
            )
        ]

    def test_generate_weekly_report_with_transactions(self, db_session, report_agent, test_transactions):
        """Test generating weekly report with transactions"""
        # Add test transactions to database
        for txn in test_transactions:
            db_session.add(txn)
        db_session.commit()

        result = report_agent.generate_weekly_report("test_user")

        assert result["success"] is True
        assert result["period"] == "weekly"
        assert result["total_spent"] == 18500.0
        assert result["num_transactions"] == 4
        assert result["average_per_transaction"] == 4625.0
        assert "food" in result["category_breakdown"]
        assert "transport" in result["category_breakdown"]
        assert "rent" in result["category_breakdown"]
        assert "entertainment" in result["category_breakdown"]

        # Check narrative contains all categories
        narrative = result["narrative"]
        assert "food" in narrative.lower()
        assert "transport" in narrative.lower()
        assert "rent" in narrative.lower()
        assert "entertainment" in narrative.lower()

    def test_generate_weekly_report_with_no_transactions(self, report_agent):
        """Test generating weekly report with no transactions"""
        result = report_agent.generate_weekly_report("test_user")

        assert result["success"] is False
        assert "no transactions found" in result["message"].lower()
        assert result["data"] is None

    def test_generate_monthly_report_with_transactions(self, db_session, report_agent, test_transactions):
        """Test generating monthly report with transactions"""
        # Add test transactions to database
        for txn in test_transactions:
            db_session.add(txn)
        db_session.commit()

        result = report_agent.generate_monthly_report("test_user")

        assert result["success"] is True
        assert result["period"] == "monthly"
        assert result["total_spent"] == 18500.0
        assert result["num_transactions"] == 4

    def test_generate_monthly_report_with_no_transactions(self, report_agent):
        """Test generating monthly report with no transactions"""
        result = report_agent.generate_monthly_report("test_user")

        assert result["success"] is False
        assert "no transactions found" in result["message"].lower()
        assert result["data"] is None

    def test_create_report_with_empty_transactions(self, report_agent):
        """Test creating report with empty transactions list"""
        result = report_agent.create_report([], "weekly")

        assert result["success"] is False
        assert "no transactions found" in result["message"].lower()
        assert result["data"] is None

    def test_create_report_with_single_transaction(self, report_agent):
        """Test creating report with single transaction"""
        now = datetime.utcnow()
        single_transaction = [
            Transaction(
                user_id="test_user",
                amount=1000.0,
                currency="PKR",
                category="food",
                description="Lunch",
                date=now
            )
        ]

        result = report_agent.create_report(single_transaction, "weekly")

        assert result["success"] is True
        assert result["total_spent"] == 1000.0
        assert result["num_transactions"] == 1
        assert result["average_per_transaction"] == 1000.0
        assert result["category_breakdown"]["food"] == 1000.0

    def test_generate_narrative_with_multiple_categories(self, report_agent):
        """Test generating narrative with multiple categories"""
        category_totals = {
            "food": 5000.0,
            "transport": 2000.0,
            "rent": 15000.0,
            "entertainment": 1000.0
        }
        total_spent = 23000.0

        narrative = report_agent.generate_narrative(category_totals, total_spent, "weekly")

        assert "23000" in narrative
        assert "food" in narrative.lower()
        assert "transport" in narrative.lower()
        assert "rent" in narrative.lower()
        assert "entertainment" in narrative.lower()

    def test_generate_chart_data(self, report_agent):
        """Test generating chart data"""
        category_totals = {
            "food": 5000.0,
            "transport": 2000.0,
            "rent": 15000.0
        }

        chart_data = report_agent.generate_chart_data(category_totals)

        assert "bar_chart" in chart_data
        assert "pie_chart" in chart_data

        bar_chart = chart_data["bar_chart"]
        assert bar_chart["categories"] == ["food", "transport", "rent"]
        assert bar_chart["values"] == [5000.0, 2000.0, 15000.0]
        assert bar_chart["labels"] == ["Food", "Transport", "Rent"]

        pie_chart = chart_data["pie_chart"]
        assert len(pie_chart["percentages"]) == 3
        assert sum(pie_chart["percentages"]) == pytest.approx(100.0, abs=0.1)