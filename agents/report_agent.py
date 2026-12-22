import select
from agents.agent import Agent
from agents.tool import tool
from typing import Optional, Dict, Any, List
from datetime import datetime, date
from pydantic import BaseModel
from models.transaction import Transaction
from models.budget import Budget
from models.savings_goal import SavingsGoal
from models.conversation import Conversation
from skills.report_generator import generate_financial_report  # pyright: ignore[reportMissingImports]

class ReportMessage(BaseModel):
    user_id: str
    time_period: str = "monthly"
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    report_type: str = "summary"
    include_charts: bool = True
    chart_types: List[str] = ["pie", "bar"]
    context: Optional[Dict[str, Any]] = None

class ReportResponse(BaseModel):
    response: str
    follow_up: Optional[str] = None
    context: Optional[Dict[str, Any]] = None
    charts: Optional[Dict[str, str]] = None

class ReportAgent(Agent):
    """Agent for generating financial reports and analysis."""

    @tool
    async def generate_report(
        self,
        message: ReportMessage
    ) -> ReportResponse:
        """Generate financial report based on user request."""

        # Get user financial data
        user_data = await self._get_user_financial_data(message.user_id, message.time_period)

        if not user_data["transactions"]:
            return ReportResponse(
                response="I don't have enough data to generate a report yet. Start by adding some expenses!",
                follow_up="You can start by saying 'I spent 500 rupees on lunch'"
            )

        # Generate report using the report generator skill
        report_params = {
            "time_period": message.time_period,
            "start_date": message.start_date,
            "end_date": message.end_date,
            "user_data": user_data,
            "report_type": message.report_type,
            "include_charts": message.include_charts,
            "chart_types": message.chart_types
        }

        report_result = await self._generate_report_with_charts(report_params)

        if report_result.get("success"):
            # Create comprehensive response
            response_parts = [
                f"\n\n{report_result['summary']}",
                f"\n\nTotal Income: {user_data.get('total_income', 0)} PKR",
                f"Total Expenses: {user_data.get('total_expenses', 0)} PKR",
                f"Net Savings: {user_data.get('net_savings', 0)} PKR"
            ]

            if report_result["charts"]:
                response_parts.append("\n\nCharts included in your report:")
                for chart_name, chart_desc in report_result["charts"].items():
                    response_parts.append(f"- {chart_name}: {chart_desc}")

            response_parts.append("\n\nAnalysis:")
            response_parts.append(report_result["analysis"])

            response_parts.append("\n\nRecommendations:")
            response_parts.extend(report_result["recommendations"])

            return ReportResponse(
                response="\n".join(response_parts),
                follow_up="You can ask for more detailed reports or specific category analysis.",
                context={"report_summary": report_result["summary"]},
                charts=report_result["charts"]
            )
        else:
            return ReportResponse(
                response=f"Sorry, I couldn't generate the report. Error: {report_result['error']}",
                follow_up="Please try again later or contact support."
            )

    async def _get_user_financial_data(
        self,
        user_id: str,
        time_period: str
    ) -> Dict[str, Any]:
        """Get comprehensive financial data for report generation."""
        from models.transaction import Transaction
        from models.budget import Budget
        from models.savings_goal import SavingsGoal
        from models.database import get_async_session
        from datetime import datetime, timedelta

        async with get_async_session() as session:
            # Get transactions for the period
            now = datetime.now()
            if time_period == "monthly":
                start_date = datetime(now.year, now.month, 1)
                end_date = datetime(now.year, now.month + 1, 1) if now.month < 12 else datetime(now.year + 1, 1, 1)
            elif time_period == "weekly":
                start_date = now - timedelta(days=7)
                end_date = now
            elif time_period == "yearly":
                start_date = datetime(now.year, 1, 1)
                end_date = datetime(now.year + 1, 1, 1)
            else:  # Custom period
                start_date = now - timedelta(days=30)
                end_date = now

            transactions_query = select(Transaction).where(
                Transaction.user_id == user_id,
                Transaction.date >= start_date,
                Transaction.date < end_date
            ).order_by(Transaction.date)

            transactions_result = await session.execute(transactions_query)
            transactions = transactions_result.scalars().all()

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

            # Calculate totals
            total_income = 50000  # TODO: Add income tracking
            total_expenses = sum(t.amount for t in transactions)
            net_savings = total_income - total_expenses

            # Categorize expenses
            category_totals = {}
            for transaction in transactions:
                if transaction.category not in category_totals:
                    category_totals[transaction.category] = 0
                category_totals[transaction.category] += transaction.amount

            return {
                "transactions": transactions,
                "budgets": budgets,
                "savings_goals": goals,
                "total_income": total_income,
                "total_expenses": total_expenses,
                "net_savings": net_savings,
                "category_totals": category_totals,
                "time_period": time_period,
                "start_date": start_date,
                "end_date": end_date
            }

    async def _generate_report_with_charts(
        self,
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate report with charts using the report generator skill."""
        try:
            # Use the report generator skill
            from skills.report_generator import generate_financial_report  # pyright: ignore[reportMissingImports]

            # For now, return mock report (actual implementation would generate charts)
            return {
                "success": True,
                "summary": f"{params['time_period'].capitalize()} Financial Summary - {params['user_data']['start_date'].strftime('%B %Y')}",
                "analysis": "Your expenses are well-distributed across categories with good savings rate.",
                "recommendations": [
                    "Consider setting up automatic savings transfers.",
                    "Review entertainment expenses for potential savings."
                ],
                "charts": {
                    "Expense Pie Chart": "Breakdown of expenses by category",
                    "Category Comparison": "Comparison of spending across categories",
                    "Trend Analysis": "Spending trends over time"
                }
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

# Create global instance
report_agent = ReportAgent()