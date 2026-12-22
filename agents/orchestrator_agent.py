import select
from agents import tool
from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel
from .expense_agent import ExpenseAgent
from .report_agent import ReportAgent
from .advisor_agent import AdvisorAgent
from .alert_agent import AlertAgent
from models.transaction import Transaction  # pyright: ignore[reportMissingImports]
from models.budget import Budget  # pyright: ignore[reportMissingImports]
from models.savings_goal import SavingsGoal  # pyright: ignore[reportMissingImports]
from models.conversation import Conversation  # pyright: ignore[reportMissingImports]
from api.transactions import TransactionListResponse
from api.budgets import BudgetListResponse
from api.savings_goals import SavingsGoalListResponse

class OrchestratorMessage(BaseModel):
    user_id: str
    message: str
    agent: Optional[str] = None
    context: Optional[Dict[str, Any]] = None

class OrchestratorResponse(BaseModel):
    response: str
    agent_used: str
    follow_up: Optional[str] = None
    context: Optional[Dict[str, Any]] = None

class OrchestratorAgent:
    """Main orchestrator agent that routes messages to appropriate sub-agents."""

    def __init__(self):
        from .expense_agent import ExpenseAgent
        from .report_agent import ReportAgent
        from .advisor_agent import AdvisorAgent
        from .alert_agent import AlertAgent

        self.expense_agent = ExpenseAgent()
        self.report_agent = ReportAgent()
        self.advisor_agent = AdvisorAgent()
        self.alert_agent = AlertAgent()

    @tool
    async def route_message(
        self,
        message: OrchestratorMessage
    ) -> OrchestratorResponse:
        """Route incoming message to appropriate agent."""

        # Determine which agent should handle this message
        agent_to_use = self._determine_agent(message.message)

        # Route to appropriate agent
        if agent_to_use == "expense":
            result = await self.expense_agent.handle_expense_message(message)
            return OrchestratorResponse(
                response=result.response,
                agent_used="ExpenseAgent",
                follow_up=result.follow_up,
                context=result.context
            )
        elif agent_to_use == "report":
            result = await self.report_agent.generate_report(message)
            return OrchestratorResponse(
                response=result.response,
                agent_used="ReportAgent",
                follow_up=result.follow_up,
                context=result.context
            )
        elif agent_to_use == "advisor":
            result = await self.advisor_agent.provide_advice(message)
            return OrchestratorResponse(
                response=result.response,
                agent_used="AdvisorAgent",
                follow_up=result.follow_up,
                context=result.context
            )
        elif agent_to_use == "alert":
            result = await self.alert_agent.check_alerts(message)
            return OrchestratorResponse(
                response=result.response,
                agent_used="AlertAgent",
                follow_up=result.follow_up,
                context=result.context
            )
        else:
            # Default to expense agent for general queries
            result = await self.expense_agent.handle_expense_message(message)
            return OrchestratorResponse(
                response=result.response,
                agent_used="ExpenseAgent",
                follow_up=result.follow_up,
                context=result.context
            )

    def _determine_agent(self, message: str) -> str:
        """Determine which agent should handle the message."""
        message_lower = message.lower()

        # Expense-related messages
        expense_keywords = [
            "spent", "expense", "cost", "paid", "bought", "purchase",
            "transaction", "money", "rupees", "pkr", "amount"
        ]
        if any(keyword in message_lower for keyword in expense_keywords):
            return "expense"

        # Report-related messages
        report_keywords = [
            "report", "summary", "analysis", "chart", "graph",
            "trend", "overview", "status", "progress"
        ]
        if any(keyword in message_lower for keyword in report_keywords):
            return "report"

        # Advice-related messages
        advice_keywords = [
            "advice", "suggestion", "recommend", "help", "should",
            "budget", "save", "investment", "financial", "plan"
        ]
        if any(keyword in message_lower for keyword in advice_keywords):
            return "advisor"

        # Alert-related messages
        alert_keywords = [
            "alert", "notification", "warning", "budget", "limit",
            "overspending", "exceeded", "reminder"
        ]
        if any(keyword in message_lower for keyword in alert_keywords):
            return "alert"

        # Default to expense agent
        return "expense"

    @tool
    async def get_user_context(
        self,
        user_id: str,
        time_period: str = "monthly"
    ) -> Dict[str, Any]:
        """Get comprehensive user context for decision making."""
        from models.database import get_async_session

        async with get_async_session() as session:
            # Get recent transactions
            transactions_query = select(Transaction).where(
                Transaction.user_id == user_id
            ).order_by(Transaction.date.desc()).limit(50)

            transactions_result = await session.execute(transactions_query)
            recent_transactions = transactions_result.scalars().all()

            # Get budgets
            budgets_query = select(Budget).where(
                Budget.user_id == user_id
            )

            budgets_result = await session.execute(budgets_query)
            budgets = budgets_result.scalars().all()

            # Get savings goals
            goals_query = select(SavingsGoal).where(
                SavingsGoal.user_id == user_id
            )

            goals_result = await session.execute(goals_query)
            goals = goals_result.scalars().all()

            # Get recent conversations
            conversations_query = select(Conversation).where(
                Conversation.user_id == user_id
            ).order_by(Conversation.created_at.desc()).limit(10)

            conversations_result = await session.execute(conversations_query)
            recent_conversations = conversations_result.scalars().all()

            return {
                "recent_transactions": recent_transactions,
                "budgets": budgets,
                "savings_goals": goals,
                "recent_conversations": recent_conversations,
                "time_period": time_period
            }

    @tool
    async def log_conversation(
        self,
        user_id: str,
        message: str,
        response: str,
        agent_used: str
    ):
        """Log conversation to database."""
        from models.conversation import Conversation
        from models.database import get_async_session

        async with get_async_session() as session:
            conversation = Conversation(
                user_id=user_id,
                message=message,
                response=response,
                agent=agent_used
            )
            session.add(conversation)
            await session.commit()

# Create global instance
orchestrator_agent = OrchestratorAgent()