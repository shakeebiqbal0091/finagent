"""
Budget Advisor skill implementation.

Provides financial advice based on spending patterns, 50/30/20 budgeting rule,
and culturally relevant guidance for Pakistani students.
"""

from typing import Dict, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict


def analyze_spending(transactions: List[Dict], budgets: List[Dict]) -> Dict:
    """Analyze spending patterns and compare against budgets."""
    analysis = {
        'total_spending': 0,
        'by_category': defaultdict(float),
        'overspending': [],
        'underspending': [],
        'savings_rate': 0
    }

    # Calculate total spending and by category
    for txn in transactions:
        analysis['total_spending'] += txn['amount']
        analysis['by_category'][txn['category']] += txn['amount']

    # Compare against budgets
    for budget in budgets:
        category = budget['category']
        spent = analysis['by_category'].get(category, 0)
        percentage = (spent / budget['monthly_limit']) * 100 if budget['monthly_limit'] > 0 else 0

        if percentage > 100:
            analysis['overspending'].append({
                'category': category,
                'spent': spent,
                'budget': budget['monthly_limit'],
                'percentage': percentage
            })
        elif percentage > 0:
            analysis['underspending'].append({
                'category': category,
                'spent': spent,
                'budget': budget['monthly_limit'],
                'percentage': percentage
            })

    # Calculate savings rate (simplified)
    analysis['savings_rate'] = 0  # Would need income data for accurate calculation

    return analysis


def provide_financial_advice(user_id: str, transactions: List[Dict], budgets: List[Dict]) -> str:
    """Generate personalized financial advice."""
    analysis = analyze_spending(transactions, budgets)

    advice = []

    # Check for overspending
    if analysis['overspending']:
        for overspend in analysis['overspending']:
            category = overspend['category']
            spent = overspend['spent']
            budget = overspend['budget']
            percentage = overspend['percentage']

            if category == 'food':
                advice.append(f"You've spent {percentage:.0f}% of your food budget. Try these tips:\n"
                           f"- Cook at home more often (saves 50-70% vs eating out)\n"
                           f"- Buy groceries in bulk from wholesale markets\n"
                           f"- Use student discounts at campus canteens\n"
                           f"- Track daily food expenses to stay aware")
            elif category == 'transport':
                advice.append(f"Transport costs are high ({percentage:.0f}% of budget). Consider:\n"
                           f"- Using public transport instead of ride-sharing\n"
                           f"- Carpooling with classmates\n"
                           f"- Walking or cycling for short distances\n"
                           f"- Getting student discounts on monthly passes")
            elif category == 'rent':
                advice.append(f"Rent is {percentage:.0f}% of your needs budget. If possible:\n"
                           f"- Consider sharing accommodation with roommates\n"
                           f"- Look for student housing near campus\n"
                           f"- Negotiate rent with landlord\n"
                           f"- Check if utilities can be reduced")
            else:
                advice.append(f"You're overspending in {category} ({percentage:.0f}% of budget). Try to:\n"
                           f"- Track all expenses in this category\n"
                           f"- Set a daily/weekly limit\n"
                           f"- Find cheaper alternatives\n"
                           f"- Use budgeting apps to stay aware")

    # Check for good savings habits
    if analysis['savings_rate'] > 0.2:  # 20% or more
        advice.append("Great job! You're saving more than the recommended 20% of your income. Keep it up! Consider:\n"
                   "- Opening a halal savings account\n"
                   "- Setting up automatic transfers to savings\n"
                   "- Starting a small emergency fund (aim for 3-6 months of expenses)")

    # General advice if no specific issues
    if not advice:
        advice.append("As a student in Pakistan, focus on:\n"
                   "- Building an emergency fund (even small amounts add up)\n"
                   "- Avoiding interest-based loans\n"
                   "- Using student discounts and public transport\n"
                   "- Starting halal investments early (even small amounts)")

    return "\n\n".join(advice)


def get_budget_status(category: str, user_id: str, transactions: List[Dict], budgets: List[Dict]) -> Optional[Dict]:
    """Get budget status for a specific category."""
    # Find budget for this category
    budget = next((b for b in budgets if b['category'] == category), None)
    if not budget:
        return None

    # Calculate spending in this category
    spent = sum(txn['amount'] for txn in transactions if txn['category'] == category)
    percentage = (spent / budget['monthly_limit']) * 100 if budget['monthly_limit'] > 0 else 0

    return {
        'category': category,
        'spent': spent,
        'budget': budget['monthly_limit'],
        'percentage_used': percentage
    }


# Example usage:
if __name__ == "__main__":
    # Sample data
    transactions = [
        {'amount': 1500, 'category': 'food', 'date': '2024-03-10'},
        {'amount': 2000, 'category': 'transport', 'date': '2024-03-11'},
        {'amount': 8000, 'category': 'rent', 'date': '2024-03-01'},
        {'amount': 500, 'category': 'entertainment', 'date': '2024-03-15'}
    ]

    budgets = [
        {'category': 'food', 'monthly_limit': 6000},
        {'category': 'transport', 'monthly_limit': 3000},
        {'category': 'rent', 'monthly_limit': 10000},
        {'category': 'entertainment', 'monthly_limit': 2000}
    ]

    advice = provide_financial_advice("test_user", transactions, budgets)
    print("Financial Advice:")
    print(advice)