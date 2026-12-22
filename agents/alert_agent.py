import select
from agents.agent import Agent
from agents.tool import tool
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from pydantic import BaseModel
from models.transaction import Transaction
from models.budget import Budget
from models.savings_goal import SavingsGoal
from models.conversation import Conversation

class AlertMessage(BaseModel):
    user_id: str
    context: Optional[Dict[str, Any]] = None

class AlertResponse(BaseModel):
    response: str
    follow_up: Optional[str] = None
    context: Optional[Dict[str, Any]] = None
    alerts: Optional[List[Dict[str, Any]]] = None

class AlertAgent(Agent):
    """Agent for monitoring budgets and triggering alerts."""

    @tool
    async def check_alerts(
        self,
        message: AlertMessage
    ) -> AlertResponse:
        """Check for budget and financial alerts."""

        # Get user financial data
        user_data = await self._get_user_financial_data(message.user_id)

        # Check for various alerts
        alerts = []

        # Budget alerts
        budget_alerts = await self._check_budget_alerts(user_data)
        if budget_alerts:
            alerts.extend(budget_alerts)

        # Savings goal alerts
        goal_alerts = await self._check_goal_alerts(user_data)
        if goal_alerts:
            alerts.extend(goal_alerts)

        # Spending pattern alerts
        pattern_alerts = await self._check_spending_patterns(user_data)
        if pattern_alerts:
            alerts.extend(pattern_alerts)

        # Create response
        if alerts:
            alert_list = "\n".join([f"• {alert['message']}" for alert in alerts])
            response = f"Here are your current financial alerts:\n\n{alert_list}"

            return AlertResponse(
                response=response,
                follow_up="You can ask for more details about any alert or how to address them.",
                context={"active_alerts": alerts},
                alerts=alerts
            )
        else:
            return AlertResponse(
                response="No active alerts. Your finances are looking good!",
                follow_up="Keep up the good work with your budgeting and savings.",
                context={"active_alerts": []}
            )

    async def _get_user_financial_data(self, user_id: str) -> Dict[str, Any]:
        """Get comprehensive financial data for alert checking."""
        from models.transaction import Transaction
        from models.budget import Budget
        from models.savings_goal import SavingsGoal
        from models.database import get_async_session
        from datetime import datetime

        async with get_async_session() as session:
            # Get recent transactions (last 30 days)
            thirty_days_ago = datetime.now() - timedelta(days=30)
            transactions_query = select(Transaction).where(
                Transaction.user_id == user_id,
                Transaction.date >= thirty_days_ago
            ).order_by(Transaction.date.desc())

            transactions_result = await session.execute(transactions_query)
            transactions = transactions_result.scalars().all()

            # Get all budgets
            budgets_query = select(Budget).where(
                Budget.user_id == user_id
            )

            budgets_result = await session.execute(budgets_query)
            budgets = budgets_result.scalars().all()

            # Get all savings goals
            goals_query = select(SavingsGoal).where(
                SavingsGoal.user_id == user_id
            )

            goals_result = await session.execute(goals_query)
            goals = goals_result.scalars().all()

            # Calculate spending by category
            category_totals = {}
            for transaction in transactions:
                if transaction.category not in category_totals:
                    category_totals[transaction.category] = 0
                category_totals[transaction.category] += transaction.amount

            return {
                "user_id": user_id,
                "transactions": transactions,
                "budgets": budgets,
                "savings_goals": goals,
                "category_totals": category_totals,
                "total_spent_last_30_days": sum(category_totals.values()),
                "num_transactions_last_30_days": len(transactions),
                "last_updated": datetime.now()
            }

    async def _check_budget_alerts(self, user_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check for budget-related alerts."""
        alerts = []
        current_date = datetime.now()
        current_month_start = datetime(current_date.year, current_date.month, 1)

        for budget in user_data["budgets"]:
            # Calculate spending in current month for this category
            monthly_spending = sum(
                t.amount for t in user_data["transactions"]
                if t.category == budget.category and t.date >= current_month_start
            )

            # Calculate percentage used
            percentage_used = (monthly_spending / budget.monthly_limit) * 100 if budget.monthly_limit > 0 else 0

            # Check for different alert levels
            if percentage_used > 90:
                alerts.append({
                    "type": "budget_critical",
                    "category": budget.category,
                    "message": f"CRITICAL: You've exceeded 90% of your {budget.category} budget! Current spending: {monthly_spending:.0f}/{budget.monthly_limit:.0f} PKR",
                    "severity": "critical",
                    "action": "Immediately reduce spending in this category"
                })
            elif percentage_used > 75:
                alerts.append({
                    "type": "budget_warning",
                    "category": budget.category,
                    "message": f"WARNING: You've used {percentage_used:.0f}% of your {budget.category} budget. Current spending: {monthly_spending:.0f}/{budget.monthly_limit:.0f} PKR",
                    "severity": "warning",
                    "action": "Consider reducing spending in this category"
                })

        return alerts

    async def _check_goal_alerts(self, user_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check for savings goal-related alerts."""
        alerts = []
        today = datetime.now().date()

        for goal in user_data["savings_goals"]:
            # Calculate progress
            progress_percentage = (goal.saved_amount / goal.target_amount) * 100 if goal.target_amount > 0 else 0

            # Check if goal is at risk
            if goal.deadline:
                days_remaining = (goal.deadline - today).days
                required_monthly_savings = (goal.target_amount - goal.saved_amount) / max(1, (goal.deadline - today).days / 30)

                # Check if behind schedule
                if progress_percentage < 50 and days_remaining < 60:
                    alerts.append({
                        "type": "goal_behind_schedule",
                        "goal_name": goal.goal_name,
                        "message": f"Your goal '{goal.goal_name}' is behind schedule. Only {days_remaining} days left and you're {progress_percentage:.0f}% complete. You need to save {required_monthly_savings:.0f} PKR per month to reach your target.",
                        "severity": "warning",
                        "action": f"Increase monthly savings for '{goal.goal_name}' or consider extending the deadline"
                    })
                # Check if close to completion
                elif progress_percentage > 90 and days_remaining > 30:
                    alerts.append({
                        "type": "goal_ahead_schedule",
                        "goal_name": goal.goal_name,
                        "message": f"Congratulations! You're {progress_percentage:.0f}% complete with your goal '{goal.goal_name}'. You're ahead of schedule with {days_remaining} days remaining.",
                        "severity": "info",
                        "action": "Consider increasing contributions to reach goal faster or adjust deadline"
                    })

        return alerts

    async def _check_spending_patterns(self, user_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check for unusual spending patterns."""
        alerts = []
        current_date = datetime.now()

        # Check for recent unusual spending
        recent_transactions = [
            t for t in user_data["transactions"]
            if (current_date - t.date).days <= 7
        ]

        if recent_transactions:
            # Check for high-value transactions
            high_value_transactions = [
                t for t in recent_transactions
                if t.amount > 5000  # Threshold for high-value
            ]

            if high_value_transactions:
                for transaction in high_value_transactions:
                    alerts.append({
                        "type": "high_value_transaction",
                        "transaction_id": transaction.id,
                        "message": f"High-value transaction detected: {transaction.amount:.0f} PKR for {transaction.category} - {transaction.description}",
                        "severity": "info",
                        "action": "Review this transaction to ensure it was intentional"
                    })

            # Check for unusual category spending
            category_totals_last_week = {}
            for transaction in recent_transactions:
                if transaction.category not in category_totals_last_week:
                    category_totals_last_week[transaction.category] = 0
                category_totals_last_week[transaction.category] += transaction.amount

            # Compare with historical averages
            historical_data = await self._get_historical_spending_averages(user_data["user_id"])
            for category, amount in category_totals_last_week.items():
                historical_avg = historical_data.get(category, 0)
                if historical_avg > 0 and amount > historical_avg * 1.5:  # 50% increase
                    alerts.append({
                        "type": "unusual_category_spending",
                        "category": category,
                        "message": f"Unusual spending in {category}: {amount:.0f} PKR this week vs historical average of {historical_avg:.0f} PKR",
                        "severity": "warning",
                        "action": "Review spending in this category"
                    })

        return alerts

    async def _get_historical_spending_averages(self, user_id: str) -> Dict[str, float]:
        """Get historical spending averages for comparison."""
        from models.transaction import Transaction
        from models.database import get_async_session
        from datetime import datetime, timedelta

        async with get_async_session() as session:
            # Get transactions from last 3 months
            three_months_ago = datetime.now() - timedelta(days=90)
            transactions_query = select(Transaction).where(
                Transaction.user_id == user_id,
                Transaction.date >= three_months_ago
            )

            transactions_result = await session.execute(transactions_query)
            transactions = transactions_result.scalars().all()

            # Calculate monthly averages
            monthly_totals = {}
            for transaction in transactions:
                month_key = (transaction.date.year, transaction.date.month)
                if month_key not in monthly_totals:
                    monthly_totals[month_key] = {}
                if transaction.category not in monthly_totals[month_key]:
                    monthly_totals[month_key][transaction.category] = 0
                monthly_totals[month_key][transaction.category] += transaction.amount

            # Calculate averages
            category_averages = {}
            category_counts = {}
            for month_data in monthly_totals.values():
                for category, amount in month_data.items():
                    if category not in category_averages:
                        category_averages[category] = 0
                        category_counts[category] = 0
                    category_averages[category] += amount
                    category_counts[category] += 1

            # Calculate final averages
            final_averages = {}
            for category, total in category_averages.items():
                count = category_counts[category]
                final_averages[category] = total / count if count > 0 else 0

            return final_averages

# Create global instance
alert_agent = AlertAgent()