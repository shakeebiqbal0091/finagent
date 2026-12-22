import select
from agents.tool import tool
from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel
from models.transaction import Transaction  # pyright: ignore[reportMissingImports]
from models.budget import Budget  # pyright: ignore[reportMissingImports]
from models.savings_goal import SavingsGoal  # pyright: ignore[reportMissingImports]
from models.conversation import Conversation  # pyright: ignore[reportMissingImports]
from skills.expense_categorizer import categorize_expense  # pyright: ignore[reportMissingImports]
from api.transactions import TransactionCreate, TransactionResponse

class ExpenseMessage(BaseModel):
    user_id: str
    message: str
    context: Optional[Dict[str, Any]] = None

class ExpenseResponse(BaseModel):
    response: str
    follow_up: Optional[str] = None
    context: Optional[Dict[str, Any]] = None

class ExpenseAgent(Agent):
    """Agent for handling expense tracking and categorization."""

    @tool
    async def handle_expense_message(
        self,
        message: ExpenseMessage
    ) -> ExpenseResponse:
        """Handle incoming expense-related messages."""

        # Try to parse expense from natural language
        categorization_result = await self._parse_expense_from_message(message.message)

        if categorization_result.get("success"):
            # Create transaction in database
            transaction_result = await self._create_transaction(
                message.user_id,
                categorization_result["data"]
            )

            if transaction_result.get("success"):
                # Generate success response
                response = f"Recorded: {transaction_result['data']['amount']} PKR for {transaction_result['data']['category']} - {transaction_result['data']['description']}"

                # Check if this triggers any budget alerts
                alert_message = await self._check_budget_alerts(
                    message.user_id,
                    transaction_result["data"]
                )

                if alert_message:
                    response += f"\n\nAlert: {alert_message}"

                return ExpenseResponse(
                    response=response,
                    follow_up="You can ask for reports or advice anytime!",
                    context={"last_transaction": transaction_result["data"]}
                )
            else:
                return ExpenseResponse(
                    response=f"Sorry, I couldn't record that expense. Error: {transaction_result['error']}",
                    follow_up="Please try again or contact support."
                )
        else:
            # Handle different types of expense queries
            return await self._handle_expense_query(message)

    async def _parse_expense_from_message(self, message: str) -> Dict[str, Any]:
        """Parse expense information from natural language message."""
        try:
            # Use the expense categorizer skill
            from skills.expense_categorizer import categorize_expense  # pyright: ignore[reportMissingImports]
            result = categorize_expense(message)

            return {
                "success": True,
                "data": result
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    async def _create_transaction(
        self,
        user_id: str,
        expense_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create transaction in database."""
        from models.transaction import Transaction  # pyright: ignore[reportMissingImports]
        from models.database import get_async_session

        try:
            async with get_async_session() as session:
                transaction = Transaction(
                    user_id=user_id,
                    amount=expense_data["amount"],
                    category=expense_data["category"],
                    description=expense_data["description"],
                    date=expense_data["date"],
                    currency=expense_data["currency"]
                )
                session.add(transaction)
                await session.commit()
                await session.refresh(transaction)

                return {
                    "success": True,
                    "data": {
                        "id": transaction.id,
                        "amount": transaction.amount,
                        "category": transaction.category,
                        "description": transaction.description,
                        "date": transaction.date,
                        "currency": transaction.currency
                    }
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    async def _handle_expense_query(self, message: ExpenseMessage) -> ExpenseResponse:
        """Handle expense-related queries (not new expenses)."""
        message_lower = message.message.lower()

        # Check for recent expenses query
        if "recent" in message_lower or "last" in message_lower:
            recent_expenses = await self._get_recent_expenses(message.user_id)
            if recent_expenses:
                expense_list = "\n".join([
                    f"{exp['amount']} PKR - {exp['category']}: {exp['description']}"
                    for exp in recent_expenses[:5]
                ])
                return ExpenseResponse(
                    response=f"Here are your recent expenses:\n\n{expense_list}",
                    follow_up="You can ask for more details or reports."
                )

        # Check for category-specific query
        categories = ["food", "transport", "rent", "education", "health", "entertainment", "savings", "other"]
        for category in categories:
            if category in message_lower:
                category_expenses = await self._get_category_expenses(
                    message.user_id, category
                )
                if category_expenses:
                    total = sum(exp["amount"] for exp in category_expenses)
                    expense_list = "\n".join([
                        f"{exp['amount']} PKR - {exp['description']}"
                        for exp in category_expenses[:5]
                    ])
                    return ExpenseResponse(
                        response=f"You've spent {total} PKR on {category}:\n\n{expense_list}",
                        follow_up=f"Total {category} spending this month: {total} PKR"
                    )

        # Default response for expense queries
        return ExpenseResponse(
            response="I can help you track expenses. Try saying 'I spent 500 rupees on lunch' or ask about your recent expenses.",
            follow_up="What would you like to do?"
        )

    async def _get_recent_expenses(self, user_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Get recent expenses for user."""
        from models.transaction import Transaction  # pyright: ignore[reportMissingImports]
        from models.database import get_async_session

        async with get_async_session() as session:
            query = select(Transaction).where(
                Transaction.user_id == user_id
            ).order_by(Transaction.date.desc()).limit(limit)

            result = await session.execute(query)
            transactions = result.scalars().all()

            return [{
                "id": t.id,
                "amount": t.amount,
                "category": t.category,
                "description": t.description,
                "date": t.date,
                "currency": t.currency
            } for t in transactions]

    async def _get_category_expenses(
        self,
        user_id: str,
        category: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Get expenses for specific category."""
        from models.transaction import Transaction  # pyright: ignore[reportMissingImports]
        from models.database import get_async_session

        async with get_async_session() as session:
            query = select(Transaction).where(
                Transaction.user_id == user_id,
                Transaction.category == category
            ).order_by(Transaction.date.desc()).limit(limit)

            result = await session.execute(query)
            transactions = result.scalars().all()

            return [{
                "id": t.id,
                "amount": t.amount,
                "category": t.category,
                "description": t.description,
                "date": t.date,
                "currency": t.currency
            } for t in transactions]

    async def _check_budget_alerts(
        self,
        user_id: str,
        transaction_data: Dict[str, Any]
    ) -> Optional[str]:
        """Check if transaction triggers any budget alerts."""
        from api.budgets import get_budget_status

        try:
            # Check budget status for this category
            budget_status = await get_budget_status(transaction_data["category"], user_id)

            if budget_status and budget_status["percentage_used"] > 80:
                return f"Warning: You've used {budget_status['percentage_used']:.0f}% of your {transaction_data['category']} budget!"
            elif budget_status and budget_status["percentage_used"] > 90:
                return f"Critical: You've exceeded 90% of your {transaction_data['category']} budget! Consider reducing spending."

            return None
        except:
            return None

# Create global instance
expense_agent = ExpenseAgent()