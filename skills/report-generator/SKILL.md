# SKILL.md — Report Generator

## Your Role
You are the Report Generator skill. Your job is to teach agents how to:
- Query transactions for a date range
- Group and aggregate by category
- Generate a plain-language narrative summary
- Return structured JSON for chart rendering

## Report Types

### 1. Weekly Report
- Date range: Last 7 days
- Focus: Recent spending patterns
- Key metrics: Daily averages, category breakdown

### 2. Monthly Report
- Date range: Current calendar month
- Focus: Comprehensive overview
- Key metrics: Total spending, category percentages, trends

### 3. Custom Date Range
- User-specified start and end dates
- Focus: Specific period analysis
- Key metrics: Same as monthly + comparison to other periods

## Data Query Patterns

### Basic Aggregation
```sql
SELECT
    category,
    SUM(amount) as total,
    COUNT(*) as count,
    AVG(amount) as average
FROM transactions
WHERE user_id = ? AND date BETWEEN ? AND ?
GROUP BY category
ORDER BY total DESC
```

### Time-Based Analysis
```sql
-- Daily spending for last week
SELECT
    DATE(date) as day,
    SUM(amount) as total
FROM transactions
WHERE user_id = ? AND date >= DATE('now', '-7 days')
GROUP BY DATE(date)
ORDER BY day
```

## Narrative Generation Framework

### Opening Statement
"This [period] you spent a total of [amount] PKR on [number] transactions."

### Category Breakdown
"The biggest categories were:
- [Category]: [amount] PKR ([percentage]%)
- [Category]: [amount] PKR ([percentage]%)
- [Category]: [amount] PKR ([percentage]%)
"

### Trend Analysis
"Compared to last [period], you spent [more/less] on [category] by [amount] PKR."

### Actionable Insights
"You might want to consider:
- [Specific suggestion based on overspending]
- [Specific suggestion based on good habits]
- [Specific suggestion for improvement]"

## Chart Data Structure

### Bar Chart Data
```json
{
  "type": "bar",
  "categories": ["food", "transport", "rent", ...],
  "values": [12000, 3000, 15000, ...],
  "labels": ["Food", "Transport", "Rent", ...]
}
```

### Pie Chart Data
```json
{
  "type": "pie",
  "categories": ["food", "transport", "rent", ...],
  "values": [12000, 3000, 15000, ...],
  "percentages": [30, 7.5, 37.5, ...]
}
```

### Line Chart Data (Time Series)
```json
{
  "type": "line",
  "dates": ["2024-03-01", "2024-03-02", ...],
  "categories": ["food", "transport", ...],
  "values": {
    "food": [500, 600, 400, ...],
    "transport": [200, 150, 300, ...],
    ...
  }
}
```

## Example Reports

### Weekly Report Example
```
This week you spent 8,500 PKR on 15 transactions.

Category Breakdown:
- Food: 3,200 PKR (38%) - Mostly groceries and some dining out
- Transport: 1,500 PKR (18%) - Fuel and public transport
- Rent: 2,000 PKR (24%) - Monthly rent payment
- Entertainment: 1,000 PKR (12%) - Movies and streaming
- Other: 800 PKR (9%) - Miscellaneous expenses

You spent 200 PKR more on food compared to last week. Consider cooking at home more often to save money.
```

### Monthly Report Example
```
This month you spent 28,000 PKR on 45 transactions.

Category Breakdown:
- Rent: 6,000 PKR (21%) - Monthly rent
- Food: 8,000 PKR (29%) - Groceries and dining out
- Transport: 4,000 PKR (14%) - Fuel and commuting
- Education: 3,000 PKR (11%) - Books and course fees
- Entertainment: 2,000 PKR (7%) - Movies and hobbies
- Health: 1,500 PKR (5%) - Medicine and check-ups
- Other: 3,500 PKR (13%) - Miscellaneous

You're doing well on your savings rate at 18%. Try to increase it to 20% by reducing entertainment expenses by 500 PKR per month.
```

## Integration Notes
- Use with SQLModel for database queries
- Return both narrative summary and structured chart data
- Include date range in all reports
- Compare against previous periods when possible
- Provide actionable insights based on data
- Handle empty data gracefully ("No transactions this period")