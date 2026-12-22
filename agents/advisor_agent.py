import select
from agents.agent import Agent
from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel
from models.transaction import Transaction
from models.budget import Budget
from models.savings_goal import SavingsGoal
from models.conversation import Conversation
from skills.budget_advisor import provide_financial_advice  # pyright: ignore[reportMissingImports]

class AdvisorMessage(BaseModel):
    user_id: str
    financial_data: Optional[Dict[str, Any]] = None
    goals: Optional[List[Dict[str, Any]]] = None
    context: Optional[Dict[str, Any]] = None

class AdvisorResponse(BaseModel):
    response: str
    follow_up: Optional[str] = None
    context: Optional[Dict[str, Any]] = None
    recommendations: Optional[List[str]] = None

class AdvisorAgent(Agent):
    """Agent for providing financial advice and recommendations."""

    @Agent.tool
    async def provide_advice(
        self,
        message: AdvisorMessage
    ) -> AdvisorResponse:
        """Provide personalized financial advice."""

        # Get comprehensive user financial data
        user_data = await self._get_user_financial_data(message.user_id)

        if not user_data["transactions"]:
            return AdvisorResponse(
                response="I need some financial data to provide advice. Start by adding your expenses!",
                follow_up="You can start by saying 'I spent 500 rupees on lunch'"
            )

        # Generate financial advice using the budget advisor skill
        advice_params = {
            "user_data": user_data,
            "goals": message.goals,
            "context": message.context
        }

        advice_result = await self._generate_financial_advice(advice_params)

        if advice_result.get("success"):
            # Create comprehensive advice response
            response_parts = [
                f"\n\n{advice_result['analysis']['summary']}",
                f"\n\nCurrent Financial Status:",
                f"- Monthly Income: {user_data.get('total_income', 0)} PKR",
                f"- Total Expenses: {user_data.get('total_expenses', 0)} PKR",
                f"- Net Savings: {user_data.get('net_savings', 0)} PKR",
                f"- Savings Rate: {advice_result['analysis']['savings_percentage']:.1f}%"
            ]

            if advice_result["analysis"]["goals_progress"]:
                response_parts.append("\n\nSavings Goals Progress:")
                for goal in advice_result["analysis"]["goals_progress"]:
                    response_parts.append(
                        f"- {goal['goal_name']}: {goal['progress_percentage']:.1f}% complete"
                    )

            response_parts.append("\n\nFinancial Health Assessment:")
            response_parts.append(advice_result["analysis"]["health_rating"])

            if advice_result["recommendations"]:
                response_parts.append("\n\nPersonalized Recommendations:")
                response_parts.extend(advice_result["recommendations"])

            return AdvisorResponse(
                response="\n".join(response_parts),
                follow_up="You can ask for more specific advice about any category or goal.",
                context={"advice_summary": advice_result["analysis"]["summary"]},
                recommendations=advice_result["recommendations"]
            )
        else:
            return AdvisorResponse(
                response=f"Sorry, I couldn't generate financial advice. Error: {advice_result['error']}",
                follow_up="Please try again later or contact support."
            )

    async def _get_user_financial_data(self, user_id: str) -> Dict[str, Any]:
        """Get comprehensive financial data for advice generation."""
        from models.transaction import Transaction
        from models.budget import Budget
        from models.savings_goal import SavingsGoal
        from models.database import get_async_session
        from datetime import datetime, timedelta

        async with get_async_session() as session:
            # Get all transactions
            transactions_query = select(Transaction).where(
                Transaction.user_id == user_id
            ).order_by(Transaction.date.desc())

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

            # Calculate financial metrics
            total_income = 50000  # TODO: Add income tracking
            total_expenses = sum(t.amount for t in transactions) if transactions else 0
            net_savings = total_income - total_expenses
            savings_rate = (net_savings / total_income) * 100 if total_income > 0 else 0

            # Categorize expenses
            category_totals = {}
            for transaction in transactions:
                if transaction.category not in category_totals:
                    category_totals[transaction.category] = 0
                category_totals[transaction.category] += transaction.amount

            # Calculate category percentages
            category_percentages = {}
            for category, amount in category_totals.items():
                category_percentages[category] = (amount / total_expenses) * 100 if total_expenses > 0 else 0

            # Calculate budget compliance
            budget_compliance = {}
            for budget in budgets:
                category_spending = category_totals.get(budget.category, 0)
                compliance = (category_spending / budget.monthly_limit) * 100 if budget.monthly_limit > 0 else 0
                budget_compliance[budget.category] = {
                    "budgeted": budget.monthly_limit,
                    "actual": category_spending,
                    "compliance_percentage": compliance
                }

            # Calculate goals progress
            goals_progress = []
            for goal in goals:
                progress_percentage = (goal.saved_amount / goal.target_amount) * 100 if goal.target_amount > 0 else 0
                goals_progress.append({
                    "id": goal.id,
                    "goal_name": goal.goal_name,
                    "target_amount": goal.target_amount,
                    "saved_amount": goal.saved_amount,
                    "progress_percentage": progress_percentage,
                    "deadline": goal.deadline
                })

            return {
                "user_id": user_id,
                "transactions": transactions,
                "budgets": budgets,
                "savings_goals": goals,
                "total_income": total_income,
                "total_expenses": total_expenses,
                "net_savings": net_savings,
                "savings_rate": savings_rate,
                "category_totals": category_totals,
                "category_percentages": category_percentages,
                "budget_compliance": budget_compliance,
                "goals_progress": goals_progress,
                "last_updated": datetime.now()
            }

    @Agent.tool
    async def _generate_financial_advice(
        self,
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate financial advice using the budget advisor skill."""
        try:
            # Use the budget advisor skill
            from skills.budget_advisor import provide_financial_advice  # pyright: ignore[reportMissingImports]

            # Prepare data for advice generation
            user_data = params["user_data"]
            advice_input = {
                "monthly_income": user_data["total_income"],
                "expenses": [
                    {"category": cat, "amount": amount}
                    for cat, amount in user_data["category_totals"].items()
                ],
                "savings_goals": [
                    {
                        "goal_name": goal["goal_name"],
                        "target_amount": goal["target_amount"],
                        "saved_amount": goal["saved_amount"]
                    }
                    for goal in user_data["goals_progress"]
                ]
            }

            advice_result = await provide_financial_advice(advice_input)

            # Add additional analysis
            health_rating = self._calculate_health_rating(user_data)
            goals_analysis = self._analyze_goals_progress(user_data["goals_progress"])

            return {
                "success": True,
                "analysis": {
                    "summary": advice_result["analysis"]["summary"],
                    "needs_percentage": advice_result["analysis"]["needs_percentage"],
                    "wants_percentage": advice_result["analysis"]["wants_percentage"],
                    "savings_percentage": advice_result["analysis"]["savings_percentage"],
                    "cultural_context": advice_result["analysis"]["cultural_context"],
                    "health_rating": health_rating,
                    "goals_progress": goals_analysis
                },
                "recommendations": advice_result["recommendations"],
                "actionable_steps": advice_result["actionable_steps"]
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def _calculate_health_rating(self, user_data: Dict[str, Any]) -> str:
        """Calculate overall financial health rating."""
        savings_rate = user_data["savings_rate"]
        budget_compliance = user_data["budget_compliance"]

        # Calculate average budget compliance
        if budget_compliance:
            avg_compliance = sum(
                bc["compliance_percentage"] for bc in budget_compliance.values()
            ) / len(budget_compliance)
        else:
            avg_compliance = 100

        # Determine health rating
        if savings_rate >= 20 and avg_compliance >= 80:
            return "Excellent - You're on track with savings and budget compliance"
        elif savings_rate >= 15 and avg_compliance >= 70:
            return "Good - Solid foundation, room for improvement"
        elif savings_rate >= 10 and avg_compliance >= 60:
            return "Fair - Meeting minimum standards, consider optimization"
        else:
            return "Needs Improvement - Focus on increasing savings and budget control"

    def _analyze_goals_progress(self, goals_progress: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze savings goals progress."""
        analysis = []
        for goal in goals_progress:
            status = "On Track"
            if goal["progress_percentage"] < 25:
                status = "Needs Attention"
            elif goal["progress_percentage"] > 75:
                status = "Nearly Complete"

            analysis.append({
                "goal_name": goal["goal_name"],
                "progress": goal["progress_percentage"],
                "status": status
            })

        return analysis

# Create global instance
advisor_agent = AdvisorAgent()