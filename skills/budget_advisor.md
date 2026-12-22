# Budget Advisor Skill

## Purpose
Provide personalized financial advice based on the 50/30/20 budgeting rule with Pakistani cultural context.

## Input Format
Accepts user financial information:
```json
{
  "monthly_income": 50000,
  "expenses": [
    {"category": "food", "amount": 15000},
    {"category": "transport", "amount": 8000},
    {"category": "rent", "amount": 12000},
    {"category": "education", "amount": 5000},
    {"category": "health", "amount": 2000},
    {"category": "entertainment", "amount": 3000},
    {"category": "savings", "amount": 5000}
  ],
  "savings_goals": [
    {"goal_name": "Laptop", "target_amount": 100000, "saved_amount": 20000}
  ]
}
```

## Output Format
Returns structured financial advice:
```json
{
  "analysis": {
    "50_30_20_compliance": "Good",
    "needs_percentage": 50.0,
    "wants_percentage": 30.0,
    "savings_percentage": 20.0,
    "cultural_context": "Appropriate for middle-class Pakistani household"
  },
  "recommendations": [
    "Consider reducing entertainment expenses by 500 PKR monthly",
    "Increase savings by 1000 PKR to reach your laptop goal faster"
  ],
  "actionable_steps": [
    "Set up automatic savings transfer of 5000 PKR",
    "Review grocery expenses for potential savings"
  ]
}
```

## 50/30/20 Rule Application

### Needs (50%)
- **Rent**: 12,000 PKR (24% of income)
- **Food**: 15,000 PKR (30% of income)
- **Transport**: 8,000 PKR (16% of income)
- **Health**: 2,000 PKR (4% of income)

### Wants (30%)
- **Entertainment**: 3,000 PKR (6% of income)
- **Education**: 5,000 PKR (10% of income)

### Savings (20%)
- **Savings**: 5,000 PKR (10% of income)

## Cultural Context

### Pakistani Middle-Class Standards
- **Rent**: Should be 20-30% of income in major cities
- **Food**: 25-35% including groceries and dining out
- **Transport**: 10-15% for car owners, 5-10% for public transport
- **Education**: 5-10% for families with children
- **Healthcare**: 3-5% for routine care
- **Entertainment**: 5-10% for family activities
- **Savings**: Minimum 10%, ideally 20%

### Local Considerations
- Inflation impact on food and utilities
- Rising fuel costs affecting transport
- Education inflation (5-10% annually)
- Healthcare costs (rising 8-12% annually)
- Cultural emphasis on family support and savings

## Analysis Metrics

### Compliance Levels
- **Excellent**: All categories within 5% of target
- **Good**: All categories within 10% of target
- **Fair**: Some categories over/under by 10-20%
- **Poor**: Multiple categories over/under by 20%+

### Specific Checks
1. **Needs vs Wants Balance**: Are essential expenses under control?
2. **Savings Adequacy**: Is savings rate meeting 20% target?
3. **Category Distribution**: Are expenses aligned with cultural norms?
4. **Goal Progress**: Are savings goals on track?

## Recommendations Framework

### High Priority (Immediate Action)
- Overspending in essential categories (rent, food)
- Savings below 10%
- Emergency fund not established (3-6 months expenses)

### Medium Priority (1-3 months)
- Entertainment expenses above 10%
- Education costs not planned
- Transportation inefficiencies

### Low Priority (3-6 months)
- Investment diversification
- Luxury expense optimization
- Long-term financial planning

## Actionable Steps

### Quick Wins (Immediate)
1. Track daily expenses for 1 week
2. Set up automatic savings transfer
3. Review subscriptions and memberships
4. Compare utility providers

### Medium Term (1-3 months)
1. Create emergency fund
2. Set up investment accounts
3. Review insurance coverage
4. Plan for major expenses

### Long Term (3-6 months)
1. Develop investment strategy
2. Plan for education expenses
3. Retirement planning
4. Estate planning

## Examples

### Good Financial Health
```json
{
  "monthly_income": 60000,
  "expenses": [
    {"category": "rent", "amount": 15000},
    {"category": "food", "amount": 18000},
    {"category": "transport", "amount": 6000},
    {"category": "health", "amount": 2000},
    {"category": "education", "amount": 3000},
    {"category": "entertainment", "amount": 4000},
    {"category": "savings", "amount": 12000}
  ]
}
```
Analysis: 50/30/20 compliant, good savings rate, culturally appropriate.

### Needs Improvement
```json
{
  "monthly_income": 40000,
  "expenses": [
    {"category": "rent", "amount": 18000},
    {"category": "food", "amount": 12000},
    {"category": "transport", "amount": 5000},
    {"category": "entertainment", "amount": 8000},
    {"category": "savings", "amount": 2000}
  ]
}
```
Analysis: Rent too high (45% of income), savings too low (5%), entertainment excessive.
Recommendations: Reduce entertainment, find cheaper accommodation, increase savings.

## Testing
Test with various scenarios:
1. Different income levels (entry-level, middle-class, senior)
2. Family sizes (single, couple, family with children)
3. City vs rural contexts
4. Different expense patterns
5. Special circumstances (medical emergencies, education expenses)