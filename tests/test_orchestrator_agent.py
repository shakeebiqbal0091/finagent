import pytest  # pyright: ignore[reportMissingImports]
from agents.orchestrator import orchestrator_agent
from agents.expense_agent import expense_agent
from agents.report_agent import report_agent
from agents.advisor_agent import advisor_agent
from agents.alert_agent import alert_agent
from models.database import Transaction, Budget, SavingsGoal, Conversation
from database import get_db
from unittest.mock import AsyncMock, patch
from datetime import datetime

@pytest.fixture
def sample_transaction_data():
    return {
        "user_id": "test_user",
        "amount": 500.0,
        "currency": "PKR",
        "category": "food",
        "description": "Lunch at restaurant",
        "date": datetime(2024, 3, 15, 12, 34, 56)
    }

@pytest.fixture
def sample_budget_data():
    return {
        "user_id": "test_user",
        "category": "food",
        "monthly_limit": 10000.0,
        "currency": "PKR"
    }

@pytest.fixture
def sample_goal_data():
    return {
        "user_id": "test_user",
        "goal_name": "Buy a laptop",
        "target_amount": 50000.0,
        "saved_amount": 0,
        "deadline": "2024-12-31",
        "currency": "PKR"
    }

@pytest.fixture
def sample_chat_message():
    return {
        "user_id": "test_user",
        "message": "I spent 500 PKR on lunch today"
    }

@pytest.fixture
def mock_db_session():
    with patch('database.get_db') as mock_get_db:
        mock_db = AsyncMock()
        mock_get_db.return_value = mock_db
        yield mock_db

class TestOrchestratorAgent:
    def test_agent_initialization(self):
        """Test orchestrator agent initialization"""
        assert orchestrator_agent.name == "orchestrator"
        assert orchestrator_agent.description == "Main orchestrator that routes user messages to appropriate sub-agents"
        assert len(orchestrator_agent.tools) == 3

    def test_load_sub_agents(self, monkeypatch):
        """Test loading of sub-agents"""
        # Mock the imports
        with patch('agents.orchestrator.expense_agent', expense_agent), \
             patch('agents.orchestrator.report_agent', report_agent), \
             patch('agents.orchestrator.advisor_agent', advisor_agent), \
             patch('agents.orchestrator.alert_agent', alert_agent):

            orchestrator_agent.load_sub_agents()

            assert "expense_agent" in orchestrator_agent.sub_agents
            assert "report_agent" in orchestrator_agent.sub_agents
            assert "advisor_agent" in orchestrator_agent.sub_agents
            assert "alert_agent" in orchestrator_agent.sub_agents

    @pytest.mark.asyncio
    async def test_route_expense_message(self, mock_db_session):
        """Test routing of expense-related messages"""
        message = "I spent 500 on lunch today"

        with patch('agents.orchestrator.expense_agent', expense_agent):
            result = await orchestrator_agent.route_message("test_user", message)

            assert result["agent"] == "expense_agent"
            assert "processing your request" in result["response"]

    @pytest.mark.asyncio
    async def test_route_report_message(self, mock_db_session):
        """Test routing of report-related messages"""
        message = "Show me my monthly report"

        with patch('agents.orchestrator.report_agent', report_agent):
            result = await orchestrator_agent.route_message("test_user", message)

            assert result["agent"] == "report_agent"
            assert "processing your request" in result["response"]

    @pytest.mark.asyncio
    async def test_route_budget_message(self, mock_db_session):
        """Test routing of budget-related messages"""
        message = "How much did I spend on food?"

        with patch('agents.orchestrator.advisor_agent', advisor_agent):
            result = await orchestrator_agent.route_message("test_user", message)

            assert result["agent"] == "advisor_agent"
            assert "processing your request" in result["response"]

    @pytest.mark.asyncio
    async def test_route_general_message(self, mock_db_session):
        """Test routing of general messages"""
        message = "How can I save more money?"

        with patch('agents.orchestrator.advisor_agent', advisor_agent):
            result = await orchestrator_agent.route_message("test_user", message)

            assert result["agent"] == "advisor_agent"
            assert "processing your request" in result["response"]

    @pytest.mark.asyncio
    async def test_analyze_intent_expense(self):
        """Test intent analysis for expense messages"""
        messages = [
            "I spent 500 on lunch",
            "Paid 200 for fuel",
            "Bought dinner for 300",
            "Spent 1000 on shopping"
        ]

        for message in messages:
            intent = orchestrator_agent.analyze_intent(message)
            assert intent == "expense", f"Failed for message: {message}"

    @pytest.mark.asyncio
    async def test_analyze_intent_report(self):
        """Test intent analysis for report messages"""
        messages = [
            "Show me my monthly report",
            "How much did I spend this month?",
            "Spending summary for last week",
            "Generate analytics report"
        ]

        for message in messages:
            intent = orchestrator_agent.analyze_intent(message)
            assert intent == "report", f"Failed for message: {message}"

    @pytest.mark.asyncio
    async def test_analyze_intent_budget(self):
        """Test intent analysis for budget messages"""
        messages = [
            "How much did I spend on food?",
            "What's my budget for transport?",
            "Am I overspending?",
            "Budget analysis please"
        ]

        for message in messages:
            intent = orchestrator_agent.analyze_intent(message)
            assert intent in ["budget", "advice"], f"Failed for message: {message}"

    @pytest.mark.asyncio
    async def test_analyze_intent_general(self):
        """Test intent analysis for general messages"""
        messages = [
            "How can I save more money?",
            "Give me some financial advice",
            "Should I invest in stocks?",
            "What's the best way to budget?"
        ]

        for message in messages:
            intent = orchestrator_agent.analyze_intent(message)
            assert intent == "advice", f"Failed for message: {message}"

    @pytest.mark.asyncio
    async def test_handoff_to_agent(self, mock_db_session):
        """Test handoff to specific agents"""
        test_cases = [
            ("expense_agent", "I spent 500 on lunch", "expense_agent"),
            ("report_agent", "Show me my monthly report", "report_agent"),
            ("advisor_agent", "How can I save more?", "advisor_agent"),
            ("alert_agent", "Am I overspending?", "alert_agent")
        ]

        for agent_name, message, expected_agent in test_cases:
            with patch(f'agents.orchestrator.{agent_name}', expense_agent if agent_name == "expense_agent" else
                       report_agent if agent_name == "report_agent" else
                       advisor_agent if agent_name == "advisor_agent" else
                       alert_agent):
                result = await orchestrator_agent.handoff_to(agent_name, "test_user", message)
                assert result["agent"] == expected_agent
                assert "processing your request" in result["response"]

    @pytest.mark.asyncio
    async def test_save_conversation(self, mock_db_session):
        """Test saving conversation to database"""
        message = "I spent 500 on lunch"
        response = "Transaction recorded successfully"
        agent = "expense_agent"
        user_id = "test_user"

        # Mock database operations
        mock_db_session.add = AsyncMock()
        mock_db_session.commit = AsyncMock()
        mock_db_session.refresh = AsyncMock()

        await orchestrator_agent.save_conversation(user_id, message, response, agent)

        # Verify database operations were called
        mock_db_session.add.assert_called_once()
        mock_db_session.commit.assert_called_once()
        mock_db_session.refresh.assert_called_once()

    @pytest.mark.asyncio
    async def test_route_empty_message(self, mock_db_session):
        """Test routing with empty message"""
        result = await orchestrator_agent.route_message("test_user", "")

        assert result["agent"] == "orchestrator"
        assert "Please enter a message" in result["response"]

    @pytest.mark.asyncio
    async def test_route_unknown_agent(self, mock_db_session):
        """Test handoff to unknown agent"""
        result = await orchestrator_agent.handoff_to("unknown_agent", "test_user", "test message")

        assert result["agent"] == "orchestrator"
        assert "not available" in result["response"]

    @pytest.mark.asyncio
    async def test_handoff_error_handling(self, mock_db_session):
        """Test error handling during handoff"""
        # Mock an agent that raises an exception
        class ErrorAgent:
            async def process_expense(self, user_id, message):
                raise Exception("Test error")

        with patch('agents.orchestrator.expense_agent', ErrorAgent()):
            result = await orchestrator_agent.handoff_to("expense_agent", "test_user", "test message")

            assert result["agent"] == "orchestrator"
            assert "Error processing" in result["response"]