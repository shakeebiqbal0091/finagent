# Goal Tracker Skill

## Purpose
Track and manage savings goals with progress monitoring, motivation, and achievement planning.

## Input Format
Accepts goal management requests:
```json
{
  "action": "create",
  "goal": {
    "goal_name": "Buy a Laptop",
    "target_amount": 100000,
    "deadline": "2026-12-31",
    "initial_contribution": 5000,
    "currency": "PKR"
  }
}
```

## Output Format
Returns goal management responses:
```json
{
  "status": "success",
  "goal_id": 123,
  "message": "Laptop savings goal created successfully",
  "progress": {
    "current_amount": 5000,
    "target_amount": 100000,
    "percentage_complete": 5,
    "days_remaining": 280,
    "monthly_contribution_needed": 21428
  },
  "motivation": "You're 5% of the way to your laptop goal! Keep going!"
}
```

## Goal Management Actions

### 1. Create Goal
- **Purpose**: Initialize new savings goal
- **Required Fields**: goal_name, target_amount, currency
- **Optional Fields**: deadline, initial_contribution, description
- **Validation**: Target amount > 0, deadline in future if provided

### 2. Update Goal
- **Purpose**: Modify existing goal parameters
- **Allowed Fields**: goal_name, target_amount, deadline, description
- **Validation**: New target amount > 0, new deadline in future

### 3. Contribute to Goal
- **Purpose**: Add funds to existing goal
- **Required Fields**: goal_id, amount
- **Validation**: Amount > 0, goal exists and active
- **Effect**: Updates saved_amount, recalculates progress

### 4. View Goal Progress
- **Purpose**: Get current status of specific goal
- **Returns**: Progress percentage, time remaining, contribution needed
- **Calculations**: Based on current saved_amount and target_amount

### 5. View All Goals
- **Purpose**: List all active savings goals
- **Returns**: Array of goal progress summaries
- **Sorting**: By deadline or creation date

### 6. Complete Goal
- **Purpose**: Mark goal as achieved
- **Effect**: Updates status to completed, archives goal
- **Celebration**: Generates achievement message

## Progress Calculations

### Percentage Complete
```
percentage_complete = (saved_amount / target_amount) * 100
```

### Monthly Contribution Needed
```
months_remaining = (deadline - today).days / 30
monthly_contribution_needed = (target_amount - saved_amount) / months_remaining
```

### Daily Contribution Needed
```
days_remaining = (deadline - today).days
daily_contribution_needed = (target_amount - saved_amount) / days_remaining
```

### Time to Goal
- **On Track**: Current contribution rate meets target
- **Behind Schedule**: Need to increase contributions
- **Ahead of Schedule**: Can reduce contributions or accelerate goal

## Motivation Framework

### Achievement Levels
- **Beginner (0-25%)**: "Great start! You're building momentum."
- **Progress (25-50%)**: "Halfway there! Keep up the good work."
- **Advanced (50-75%)**: "You're making excellent progress!"
- **Expert (75-100%)**: "Almost there! Just a little more."
- **Achieved (100%)**: "Congratulations! Goal accomplished!"

### Motivational Messages
- **Daily**: "Save just 500 PKR today to reach your goal faster!"
- **Weekly**: "This week's progress: 2% closer to your goal!"
- **Monthly**: "Monthly review: You're on track with your savings plan."
- **Milestone**: "You've reached 50% of your goal! Celebrate this achievement!"

### Cultural Context (Pakistan)
- **Family Support**: Emphasize family benefits of savings
- **Religious Perspective**: Align with Islamic principles of saving
- **Social Status**: Highlight achievement and responsibility
- **Future Planning**: Connect to education, marriage, business goals

## Achievement Planning

### SMART Goals Framework
- **Specific**: Clear, well-defined goal (e.g., "Buy Dell laptop")
- **Measurable**: Quantifiable target amount
- **Achievable**: Realistic based on income and timeline
- **Relevant**: Aligned with personal/financial priorities
- **Time-bound**: Clear deadline

### Goal Categories
- **Essential**: Education, healthcare, basic needs
- **Important**: Home, vehicle, family needs
- **Desirable**: Electronics, travel, luxury items
- **Investment**: Business, property, long-term growth

### Timeline Planning
- **Short-term (1-6 months)**: Emergency fund, small purchases
- **Medium-term (6-24 months)**: Electronics, travel, education
- **Long-term (2+ years)**: Property, business, retirement

## Examples

### Create Goal
```json
{
  "action": "create",
  "goal": {
    "goal_name": "Buy a Laptop",
    "target_amount": 100000,
    "deadline": "2026-12-31",
    "initial_contribution": 5000,
    "currency": "PKR"
  }
}
```
Response:
```json
{
  "status": "success",
  "goal_id": 123,
  "message": "Laptop savings goal created successfully",
  "progress": {
    "current_amount": 5000,
    "target_amount": 100000,
    "percentage_complete": 5,
    "days_remaining": 280,
    "monthly_contribution_needed": 21428
  },
  "motivation": "You're 5% of the way to your laptop goal! Keep going!"
}
```

### Contribute to Goal
```json
{
  "action": "contribute",
  "goal_id": 123,
  "amount": 10000
}
```
Response:
```json
{
  "status": "success",
  "message": "Successfully contributed 10000 PKR to your laptop goal",
  "new_progress": {
    "current_amount": 15000,
    "percentage_complete": 15,
    "days_remaining": 280,
    "monthly_contribution_needed": 20000
  },
  "motivation": "Great job! You've reached 15% of your laptop goal. You're making excellent progress!"
}
```

### View All Goals
```json
{
  "action": "view_all"
}
```
Response:
```json
{
  "goals": [
    {
      "id": 123,
      "goal_name": "Buy a Laptop",
      "target_amount": 100000,
      "saved_amount": 15000,
      "progress_percentage": 15,
      "deadline": "2026-12-31",
      "status": "active",
      "motivation": "You're 15% of the way to your laptop goal!"
    },
    {
      "id": 124,
      "goal_name": "Emergency Fund",
      "target_amount": 50000,
      "saved_amount": 25000,
      "progress_percentage": 50,
      "deadline": null,
      "status": "active",
      "motivation": "Halfway to your emergency fund goal!"
    }
  ]
}
```

## Testing
Test with various scenarios:
1. Different goal amounts and timelines
2. Multiple simultaneous goals
3. Deadline extensions and target adjustments
4. Large contributions vs small regular contributions
5. Goal completion and archiving
6. Error cases (negative amounts, past deadlines)