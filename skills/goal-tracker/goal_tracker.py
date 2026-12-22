"""
Goal Tracker skill implementation.

Tracks savings goals, provides progress updates, and motivates users to achieve their financial objectives.
"""

from datetime import datetime, date, timedelta
from typing import List, Dict, Optional
import math


class SavingsGoal:
    """Class to represent a savings goal."""
    def __init__(self, goal_id: str, goal_name: str, target_amount: float, current_amount: float = 0,
                 deadline: Optional[date] = None, currency: str = "PKR"):
        self.goal_id = goal_id
        self.goal_name = goal_name
        self.target_amount = target_amount
        self.current_amount = current_amount
        self.deadline = deadline
        self.currency = currency
        self.created_at = datetime.now()

    def get_progress(self) -> float:
        """Calculate progress percentage."""
        if self.target_amount <= 0:
            return 0.0
        return min((self.current_amount / self.target_amount) * 100, 100)

    def get_days_remaining(self) -> Optional[int]:
        """Calculate days remaining until deadline."""
        if not self.deadline:
            return None
        return (self.deadline - date.today()).days

    def get_monthly_savings_needed(self) -> float:
        """Calculate monthly savings needed to reach goal."""
        if not self.deadline:
            return 0.0
        days_remaining = self.get_days_remaining()
        if days_remaining and days_remaining > 0:
            months_remaining = days_remaining / 30
            return (self.target_amount - self.current_amount) / months_remaining if months_remaining > 0 else 0
        return 0.0

    def get_achievement_message(self) -> str:
        """Generate achievement message based on progress."""
        progress = self.get_progress()

        if progress >= 100:
            return f"Congratulations! You've achieved your goal: {self.goal_name} 🎉"
        elif progress >= 75:
            return f"You're 75% there! Keep up the great work on {self.goal_name} 💪"
        elif progress >= 50:
            return f"Halfway there! You've completed 50% of {self.goal_name} 🎯"
        elif progress >= 25:
            return f"You're off to a good start on {self.goal_name}! 25% complete 🚀"
        else:
            return f"Every journey starts with a single step. You're making progress on {self.goal_name} 🌱"


def create_goal(goal_name: str, target_amount: float, current_amount: float = 0,
                deadline: Optional[date] = None, currency: str = "PKR") -> Dict:
    """Create a new savings goal."""
    goal = SavingsGoal(
        goal_id=f"{goal_name}_{datetime.now().timestamp()}",
        goal_name=goal_name,
        target_amount=target_amount,
        current_amount=current_amount,
        deadline=deadline,
        currency=currency
    )

    return {
        'id': goal.goal_id,
        'name': goal.goal_name,
        'target_amount': goal.target_amount,
        'current_amount': goal.current_amount,
        'progress': goal.get_progress(),
        'deadline': goal.deadline,
        'currency': goal.currency,
        'created_at': goal.created_at,
        'message': goal.get_achievement_message()
    }


def update_goal(goal: Dict, amount_added: float = 0, new_target: Optional[float] = None,
               new_deadline: Optional[date] = None) -> Dict:
    """Update an existing goal."""
    goal['current_amount'] = min(goal['current_amount'] + amount_added, goal['target_amount'])

    if new_target is not None:
        goal['target_amount'] = new_target
        goal['progress'] = min((goal['current_amount'] / goal['target_amount']) * 100, 100)

    if new_deadline is not None:
        goal['deadline'] = new_deadline

    # Update progress after changes
    progress = min((goal['current_amount'] / goal['target_amount']) * 100, 100) if goal['target_amount'] > 0 else 0
    goal['progress'] = progress
    goal['message'] = get_achievement_message(goal)

    return goal


def get_achievement_message(goal: Dict) -> str:
    """Generate achievement message based on goal progress."""
    progress = goal['progress']

    if progress >= 100:
        return f"Congratulations! You've achieved your goal: {goal['name']} 🎉"
    elif progress >= 75:
        return f"You're 75% there! Keep up the great work on {goal['name']} 💪"
    elif progress >= 50:
        return f"Halfway there! You've completed 50% of {goal['name']} 🎯"
    elif progress >= 25:
        return f"You're off to a good start on {goal['name']}! 25% complete 🚀"
    else:
        return f"Every journey starts with a single step. You're making progress on {goal['name']} 🌱"


def get_goal_status(goal: Dict) -> Dict:
    """Get detailed status of a goal."""
    status = {
        'name': goal['name'],
        'progress': goal['progress'],
        'on_track': False,
        'message': goal['message'],
        'next_steps': []
    }

    # Check if on track
    if goal['progress'] >= 100:
        status['on_track'] = True
        status['message'] = f"Goal achieved! {goal['name']} is complete. 🎉"
    elif goal['progress'] >= 80:
        status['on_track'] = True
    elif goal['progress'] >= 50:
        status['on_track'] = True
        status['next_steps'].append("Consider increasing monthly contributions to reach your goal faster.")
    else:
        status['next_steps'].append("Review your budget to find extra savings for this goal.")

    # Add deadline information if available
    if goal['deadline']:
        days_remaining = (goal['deadline'] - date.today()).days
        if days_remaining < 30:
            status['message'] = f"Urgent: Only {days_remaining} days left to reach {goal['name']}!"
        elif days_remaining < 90:
            status['message'] = f"Time-sensitive: {days_remaining} days to achieve {goal['name']}."

    return status


def get_motivational_message(goal: Dict) -> str:
    """Get motivational message based on goal progress and type."""
    progress = goal['progress']

    # Cultural and context-specific motivation
    if progress < 20:
        return f"Every great achievement begins with the decision to try. Keep going with {goal['name']}!"
    elif progress < 50:
        return f"You're building momentum! Small steps lead to big achievements with {goal['name']}."
    elif progress < 75:
        return f"You're in the home stretch! Keep pushing toward your {goal['name']} goal."
    elif progress < 100:
        return f"Almost there! Your dedication to {goal['name']} is inspiring. Don't give up now!"
    else:
        return f"Amazing work! Your commitment to {goal['name']} has paid off. What's next?"


def get_goal_visualization(goal: Dict) -> str:
    """Generate simple text-based progress visualization."""
    progress = int(goal['progress'])
    filled = '█' * (progress // 5)
    empty = '░' * (20 - (progress // 5))

    return f"{goal['name']} [{filled}{empty}] {progress}%\n" + \
           f"Target: {goal['target_amount']} {goal['currency']}\n" + \
           f"Current: {goal['current_amount']} {goal['currency']}\n" + \
           f"Remaining: {goal['target_amount'] - goal['current_amount']} {goal['currency']}"


def calculate_optimal_contribution(goal: Dict, monthly_income: float) -> float:
    """Calculate optimal monthly contribution based on income and goal."""
    if monthly_income <= 0:
        return 0.0

    # Suggest 10-20% of income based on goal progress
    if goal['progress'] < 25:
        return min(monthly_income * 0.1, goal['target_amount'] / 12)  # 10% or 1/12th of target
    elif goal['progress'] < 50:
        return min(monthly_income * 0.15, goal['target_amount'] / 8)  # 15% or 1/8th of target
    elif goal['progress'] < 75:
        return min(monthly_income * 0.15, goal['target_amount'] / 4)  # 15% or 1/4th of target
    else:
        return min(monthly_income * 0.2, goal['target_amount'] / 2)  # 20% or 1/2 of target


def get_goal_recommendations(goal: Dict, monthly_income: float, expenses: float) -> List[str]:
    """Get personalized recommendations for achieving goal."""
    recommendations = []
    available_for_savings = monthly_income - expenses

    # Basic recommendations
    recommendations.append(f"Current monthly savings available: {available_for_savings:.2f} {goal['currency']}")

    # Optimal contribution
    optimal = calculate_optimal_contribution(goal, monthly_income)
    recommendations.append(f"Suggested monthly contribution: {optimal:.2f} {goal['currency']}")

    # Time to goal
    if optimal > 0:
        months_to_goal = (goal['target_amount'] - goal['current_amount']) / optimal
        recommendations.append(f"Estimated time to goal: {math.ceil(months_to_goal)} months")

    # Motivational tips
    if goal['progress'] < 25:
        recommendations.append("Start small and be consistent - even saving 500 PKR daily adds up!")
    elif goal['progress'] < 50:
        recommendations.append("You're making progress! Consider finding one area to cut back and redirect to savings.")
    elif goal['progress'] < 75:
        recommendations.append("Great progress! Look for ways to accelerate your savings rate.")
    else:
        recommendations.append("You're almost there! Stay focused and you'll reach your goal soon.")

    return recommendations


def get_goal_summary(goal: Dict, monthly_income: float, expenses: float) -> str:
    """Generate comprehensive goal summary."""
    status = get_goal_status(goal)
    recommendations = get_goal_recommendations(goal, monthly_income, expenses)

    summary = f"Goal: {goal['name']}\n"
    summary += f"Progress: {goal['progress']:.1f}%\n"
    summary += f"Target: {goal['target_amount']} {goal['currency']}\n"
    summary += f"Current: {goal['current_amount']} {goal['currency']}\n"
    summary += f"Remaining: {goal['target_amount'] - goal['current_amount']} {goal['currency']}\n\n"

    summary += f"Status: {status['message']}\n"
    if status['next_steps']:
        summary += "Next Steps:\n"
        for step in status['next_steps']:
            summary += f"  - {step}\n"

    summary += "\nRecommendations:\n"
    for rec in recommendations:
        summary += f"  - {rec}\n"

    return summary.strip()


# Example usage:
if __name__ == "__main__":
    # Create a sample goal
    goal = create_goal(
        goal_name="Buy a New Laptop",
        target_amount=150000,
        current_amount=30000,
        deadline=date.today() + timedelta(days=180),
        currency="PKR"
    )

    print("Goal Tracker Example:")
    print(get_goal_visualization(goal))
    print("\nStatus:")
    status = get_goal_status(goal)
    print(status['message'])
    print("\nSummary:")
    print(get_goal_summary(goal, monthly_income=50000, expenses=30000))