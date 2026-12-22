# Report Generator Skill

## Purpose
Generate comprehensive financial reports with charts and narrative summaries for personal finance analysis.

## Input Format
Accepts financial data and report parameters:
```json
{
  "time_period": "monthly",
  "start_date": "2026-03-01",
  "end_date": "2026-03-31",
  "user_id": "default_user",
  "report_type": "summary",
  "include_charts": true,
  "chart_types": ["pie", "bar", "line"],
  "categories": ["food", "transport", "rent", "education", "health", "entertainment", "savings", "other"]
}
```

## Output Format
Returns structured report with charts and narrative:
```json
{
  "summary": "March 2026 Financial Summary",
  "total_income": 50000,
  "total_expenses": 35000,
  "net_savings": 15000,
  "charts": {
    "expense_pie": "base64_image_data",
    "category_bar": "base64_image_data",
    "trend_line": "base64_image_data"
  },
  "analysis": {
    "highest_category": "food",
    "lowest_category": "health",
    "trends": "expenses increasing in entertainment category"
  },
  "recommendations": [
    "Consider reducing food expenses by 10%",
    "Entertainment spending is trending upward"
  ]
}
```

## Report Types

### 1. Summary Report
- **Purpose**: Quick overview of financial health
- **Metrics**: Total income, total expenses, net savings, expense breakdown
- **Charts**: Expense pie chart, category bar chart
- **Narrative**: Highlights key findings and trends

### 2. Detailed Report
- **Purpose**: In-depth analysis of spending patterns
- **Metrics**: Daily/weekly/monthly trends, category comparisons, budget vs actual
- **Charts**: Line charts for trends, stacked bar charts for comparisons
- **Narrative**: Detailed analysis with specific recommendations

### 3. Budget Report
- **Purpose**: Compare actual spending against budget limits
- **Metrics**: Budget compliance, over/under spending, category performance
- **Charts**: Budget vs actual bar charts, compliance gauges
- **Narrative**: Budget adherence analysis and improvement suggestions

### 4. Savings Report
- **Purpose**: Track progress toward savings goals
- **Metrics**: Goal completion percentage, time to goal, contribution analysis
- **Charts**: Goal progress bars, contribution timelines
- **Narrative**: Goal achievement status and motivation

## Chart Types

### 1. Pie Charts
- **Purpose**: Show proportion of expenses by category
- **Data**: Category vs percentage of total expenses
- **Colors**: Different color for each category
- **Labels**: Category name and percentage

### 2. Bar Charts
- **Purpose**: Compare expenses across categories
- **Data**: Category vs amount spent
- **Orientation**: Vertical bars for better readability
- **Colors**: Gradient or category-specific colors

### 3. Line Charts
- **Purpose**: Show trends over time
- **Data**: Time vs expenses/savings
- **Lines**: Different colors for different metrics
- **Markers**: Data points for clarity

### 4. Progress Bars
- **Purpose**: Show goal achievement progress
- **Data**: Current progress vs target
- **Colors**: Green for progress, red for remaining
- **Labels**: Percentage and amount

## Data Processing

### Time Period Analysis
- **Daily**: Transactions grouped by day
- **Weekly**: Transactions grouped by week
- **Monthly**: Transactions grouped by month
- **Quarterly**: Transactions grouped by quarter
- **Yearly**: Transactions grouped by year

### Category Analysis
- **Total Spent**: Sum of all expenses per category
- **Average Daily**: Average daily spending per category
- **Percentage**: Category's share of total expenses
- **Trend**: Change in spending over time

### Budget Compliance
- **Actual vs Budget**: Compare actual spending to budget limits
- **Over/Under**: Calculate over/under spending per category
- **Compliance Rate**: Percentage of categories within budget

## Narrative Generation

### Structure
1. **Introduction**: Overview of report period and key metrics
2. **Category Analysis**: Detailed breakdown of spending by category
3. **Trend Analysis**: Changes and patterns over time
4. **Budget Performance**: How well user stayed within budget
5. **Savings Progress**: Status of savings goals
6. **Recommendations**: Actionable suggestions for improvement

### Tone and Style
- **Professional**: Maintain financial credibility
- **Encouraging**: Motivate positive financial behavior
- **Clear**: Avoid jargon, explain concepts simply
- **Actionable**: Provide specific, implementable suggestions

## Examples

### Summary Report Example
```json
{
  "summary": "March 2026 Financial Summary",
  "total_income": 50000,
  "total_expenses": 35000,
  "net_savings": 15000,
  "charts": {
    "expense_pie": "base64_image_data",
    "category_bar": "base64_image_data"
  },
  "analysis": {
    "highest_category": "food",
    "lowest_category": "health",
    "trends": "expenses increasing in entertainment category"
  },
  "recommendations": [
    "Consider reducing food expenses by 10%",
    "Entertainment spending is trending upward"
  ]
}
```

### Detailed Report Example
```json
{
  "summary": "March 2026 Detailed Financial Analysis",
  "period": "2026-03-01 to 2026-03-31",
  "daily_averages": {
    "total": 1129,
    "food": 484,
    "transport": 258,
    "entertainment": 97
  },
  "weekly_trends": {
    "week1": 7800,
    "week2": 8200,
    "week3": 9000,
    "week4": 10000
  },
  "budget_compliance": {
    "food": {"budget": 15000, "actual": 15000, "compliance": 100},
    "entertainment": {"budget": 5000, "actual": 6000, "compliance": 83}
  },
  "charts": {
    "weekly_trend": "base64_image_data",
    "budget_vs_actual": "base64_image_data"
  },
  "narrative": "Your expenses increased by 15% in the last week of March, primarily due to higher entertainment spending. Food expenses remained within budget but could be optimized further."
}
```

## Testing
Test with various scenarios:
1. Different time periods (daily, weekly, monthly)
2. Various expense patterns
3. Budget vs actual comparisons
4. Multiple chart types
5. Edge cases (no expenses, all expenses in one category)