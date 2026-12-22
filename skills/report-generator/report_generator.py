"""
Report Generator skill implementation.

Generates financial reports, charts, and narrative summaries from transaction data.
Provides insights and trends for user spending patterns.
"""

from typing import List, Dict, Any
from datetime import datetime, timedelta
from collections import defaultdict
import statistics


def calculate_spending_trends(transactions: List[Dict], period: str = "monthly") -> Dict:
    """Calculate spending trends over specified period."""
    trends = {
        'total_spending': 0,
        'by_category': defaultdict(float),
        'daily_averages': [],
        'weekly_trends': [],
        'monthly_trends': []
    }

    # Group by category
    for txn in transactions:
        trends['total_spending'] += txn['amount']
        trends['by_category'][txn['category']] += txn['amount']

    # Calculate daily averages
    if transactions:
        days = (transactions[-1]['date'] - transactions[0]['date']).days + 1
        trends['daily_averages'] = trends['total_spending'] / days if days > 0 else 0

    # Calculate weekly trends (simplified)
    weeks_data = defaultdict(list)
    for txn in transactions:
        week_start = txn['date'] - timedelta(days=txn['date'].weekday())
        weeks_data[week_start].append(txn['amount'])

    for week, amounts in weeks_data.items():
        trends['weekly_trends'].append({
            'week_start': week,
            'total': sum(amounts),
            'average': sum(amounts) / len(amounts) if amounts else 0
        })

    # Calculate monthly trends (simplified)
    months_data = defaultdict(list)
    for txn in transactions:
        month_key = (txn['date'].year, txn['date'].month)
        months_data[month_key].append(txn['amount'])

    for (year, month), amounts in months_data.items():
        trends['monthly_trends'].append({
            'month': f"{year}-{month:02d}",
            'total': sum(amounts),
            'average': sum(amounts) / len(amounts) if amounts else 0
        })

    return trends


def generate_financial_report(user_id: str, transactions: List[Dict], budgets: List[Dict]) -> Dict:
    """Generate comprehensive financial report."""
    report = {
        'summary': {},
        'category_breakdown': {},
        'trends': {},
        'insights': [],
        'charts': []
    }

    # Calculate total spending
    total_spending = sum(txn['amount'] for txn in transactions)
    report['summary']['total_spending'] = total_spending
    report['summary']['transaction_count'] = len(transactions)

    # Calculate category breakdown
    category_breakdown = defaultdict(float)
    for txn in transactions:
        category_breakdown[txn['category']] += txn['amount']

    report['category_breakdown'] = {
        category: {
            'amount': amount,
            'percentage': (amount / total_spending * 100) if total_spending > 0 else 0
        }
        for category, amount in category_breakdown.items()
    }

    # Calculate trends
    trends = calculate_spending_trends(transactions)
    report['trends'] = trends

    # Generate insights
    insights = []

    # Check for overspending
    for category, data in report['category_breakdown'].items():
        budget = next((b for b in budgets if b['category'] == category), None)
        if budget:
            spent_percentage = data['percentage']
            budget_percentage = (budget['monthly_limit'] / total_spending * 100) if total_spending > 0 else 0
            if spent_percentage > budget_percentage * 1.2:  # 20% over budget
                insights.append(f"You're spending {spent_percentage:.1f}% on {category}, which is above your budget allocation.")

    # Check for saving opportunities
    if total_spending > 0:
        top_spent = max(report['category_breakdown'].values(), key=lambda x: x['amount'])
        if top_spent['amount'] > total_spending * 0.3:  # More than 30% in one category
            category = next(k for k, v in report['category_breakdown'].items() if v['amount'] == top_spent['amount'])
            insights.append(f"Consider reducing spending in {category} as it accounts for {top_spent['percentage']:.1f}% of your expenses.")

    report['insights'] = insights

    # Generate charts data
    report['charts'] = [
        {
            'type': 'pie',
            'title': 'Spending by Category',
            'data': [
                {'category': cat, 'amount': data['amount'], 'percentage': data['percentage']}
                for cat, data in report['category_breakdown'].items()
            ]
        },
        {
            'type': 'bar',
            'title': 'Weekly Spending Trends',
            'data': [
                {'week': f"{week['week_start'].month}/{week['week_start'].day}", 'amount': week['total']}
                for week in trends['weekly_trends'][-4:]  # Last 4 weeks
            ]
        }
    ]

    return report


def generate_narrative_summary(report: Dict) -> str:
    """Generate narrative summary from report data."""
    if not report['summary']:
        return "No transactions found yet. Start by adding your expenses!"

    total_spending = report['summary']['total_spending']
    transaction_count = report['summary']['transaction_count']

    summary = f"You've recorded {transaction_count} transactions totaling {total_spending:.2f} PKR this month.\n\n"

    # Category breakdown
    if report['category_breakdown']:
        summary += "Spending by Category:\n"
        for category, data in sorted(report['category_breakdown'].items(), key=lambda x: x[1]['amount'], reverse=True):
            summary += f"  - {category.title()}: {data['amount']:.2f} PKR ({data['percentage']:.1f}%)
"
        summary += "\n"

    # Insights
    if report['insights']:
        summary += "Key Insights:\n"
        for insight in report['insights']:
            summary += f"  • {insight}\n"
        summary += "\n"

    # Trends
    if report['trends']['weekly_trends']:
        latest_week = report['trends']['weekly_trends'][-1]
        previous_week = report['trends']['weekly_trends'][-2] if len(report['trends']['weekly_trends']) > 1 else None
        if previous_week:
            change = latest_week['total'] - previous_week['total']
            change_percent = (change / previous_week['total'] * 100) if previous_week['total'] > 0 else 0
            change_dir = "increased" if change > 0 else "decreased"
            summary += f"This week's spending {change_dir} by {abs(change):.2f} PKR ({change_percent:.1f}%) compared to last week.\n"

    # Recommendations
    if report['insights']:
        summary += "\nTo improve your finances, consider:\n"
        for insight in report['insights']:
            if "consider" in insight.lower():
                summary += f"  - {insight.split(':')[-1].strip()}\n"

    return summary.strip()


def generate_budget_comparison(transactions: List[Dict], budgets: List[Dict]) -> Dict:
    """Generate budget vs actual comparison."""
    comparison = {
        'categories': {},
        'total_budget': 0,
        'total_spent': 0,
        'variance': 0,
        'compliance': 0
    }

    for budget in budgets:
        category = budget['category']
        spent = sum(txn['amount'] for txn in transactions if txn['category'] == category)
        budget_amount = budget['monthly_limit']

        comparison['categories'][category] = {
            'budgeted': budget_amount,
            'spent': spent,
            'variance': budget_amount - spent,
            'percentage': (spent / budget_amount * 100) if budget_amount > 0 else 0
        }

        comparison['total_budget'] += budget_amount
        comparison['total_spent'] += spent

    comparison['variance'] = comparison['total_budget'] - comparison['total_spent']
    comparison['compliance'] = (comparison['total_spent'] / comparison['total_budget'] * 100) if comparison['total_budget'] > 0 else 0

    return comparison


def generate_savings_analysis(transactions: List[Dict], income: float = 0) -> Dict:
    """Generate savings analysis from transactions."""
    analysis = {
        'total_expenses': sum(txn['amount'] for txn in transactions),
        'savings_rate': 0,
        'emergency_fund_needed': 0,
        'suggestions': []
    }

    if income > 0:
        analysis['savings_rate'] = (income - analysis['total_expenses']) / income

    # Emergency fund calculation (3-6 months of expenses)
    monthly_expenses = analysis['total_expenses']
    analysis['emergency_fund_needed'] = monthly_expenses * 4  # 4 months as middle ground

    # Suggestions
    if analysis['savings_rate'] < 0.1:  # Less than 10%
        analysis['suggestions'].append("Try to save at least 10% of your income. Start small and increase gradually.")
    elif analysis['savings_rate'] < 0.2:  # Less than 20%
        analysis['suggestions'].append("Great job saving! Consider increasing to 20% for better financial security.")

    if analysis['total_expenses'] > income * 0.8:  # Spending more than 80% of income
        analysis['suggestions'].append("Try to keep expenses below 80% of your income to ensure healthy savings.")

    return analysis


# Example usage:
if __name__ == "__main__":
    # Sample transactions
    transactions = [
        {'amount': 1500, 'category': 'food', 'date': datetime(2024, 3, 10)},
        {'amount': 2000, 'category': 'transport', 'date': datetime(2024, 3, 11)},
        {'amount': 8000, 'category': 'rent', 'date': datetime(2024, 3, 1)},
        {'amount': 500, 'category': 'entertainment', 'date': datetime(2024, 3, 15)},
        {'amount': 1000, 'category': 'food', 'date': datetime(2024, 3, 12)},
        {'amount': 3000, 'category': 'transport', 'date': datetime(2024, 3, 13)}
    ]

    # Sample budgets
    budgets = [
        {'category': 'food', 'monthly_limit': 6000},
        {'category': 'transport', 'monthly_limit': 3000},
        {'category': 'rent', 'monthly_limit': 10000},
        {'category': 'entertainment', 'monthly_limit': 2000}
    ]

    report = generate_financial_report("test_user", transactions, budgets)
    print("Financial Report:")
    print(f"Total Spending: {report['summary']['total_spending']:.2f} PKR")
    print(f"Transactions: {report['summary']['transaction_count']}")
    print("\nCategory Breakdown:")
    for category, data in report['category_breakdown'].items():
        print(f"  {category.title()}: {data['amount']:.2f} PKR ({data['percentage']:.1f}%)")
    print("\nInsights:")
    for insight in report['insights']:
        print(f"  - {insight}")
    print("\nNarrative Summary:")
    print(generate_narrative_summary(report))