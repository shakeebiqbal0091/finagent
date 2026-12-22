# Expense Categorizer Skill

## Purpose
Natural language expense parsing and categorization for financial transactions.

## Input Format
Accepts natural language descriptions of expenses. Examples:
- "I spent 500 rupees on lunch at McDonald's yesterday"
- "Paid 2000 for groceries at Hyperstar"
- "Bought new shoes for 3500 PKR"
- "Transportation cost for Uber ride was 800"
- "Dinner at KFC with friends - 1200"

## Output Format
Returns structured JSON with:
```json
{
  "amount": 500.0,
  "currency": "PKR",
  "category": "food",
  "description": "lunch at McDonald's",
  "date": "2026-03-10T12:34:56"
}
```

## Categories
Must map to one of these categories:
- `food` - restaurants, groceries, snacks
- `transport` - Uber, Careem, public transport, fuel
- `rent` - house rent, utilities
- `education` - books, courses, tuition
- `health` - medical, pharmacy, fitness
- `entertainment` - movies, games, hobbies
- `savings` - investments, deposits
- `other` - miscellaneous

## Parsing Rules
1. **Amount Extraction**: Find first numeric value (with or without currency symbol)
2. **Currency Detection**: Default to PKR if not specified
3. **Category Mapping**: Use keyword matching and context
4. **Description**: Everything else after amount and category
5. **Date**: Use current date if not specified, parse relative dates

## Category Keywords

### Food
- Keywords: lunch, dinner, breakfast, coffee, tea, meal, restaurant, McDonald's, KFC, burger, pizza, bakery
- Examples: "lunch at McDonald's", "coffee at Starbucks", "groceries from Hyperstar"

### Transport
- Keywords: Uber, Careem, taxi, bus, train, fuel, petrol, diesel, transportation, commute
- Examples: "Uber ride to work", "fuel for car", "bus ticket to Lahore"

### Rent
- Keywords: rent, house, apartment, utilities, electricity, gas, water, internet
- Examples: "house rent", "electricity bill", "internet subscription"

### Education
- Keywords: books, course, tuition, education, school, college, university, training, workshop
- Examples: "books for semester", "course fee", "tuition payment"

### Health
- Keywords: medical, doctor, hospital, pharmacy, medicine, fitness, gym, health
- Examples: "medicine from pharmacy", "gym membership", "doctor consultation"

### Entertainment
- Keywords: movie, cinema, game, hobby, entertainment, Netflix, YouTube, concert, party
- Examples: "movie ticket", "concert ticket", "Netflix subscription"

### Savings
- Keywords: investment, deposit, savings, mutual fund, stock, bond
- Examples: "mutual fund investment", "savings deposit", "stock purchase"

### Other
- Default category for uncategorized expenses

## Date Parsing
- **Today**: Use current date
- **Yesterday**: Subtract one day
- **Last week**: Subtract 7 days
- **Specific date**: Parse in DD/MM/YYYY or MM/DD/YYYY format
- **Relative**: "3 days ago", "last Monday"

## Error Handling
- Return error if amount not found
- Return error if amount is negative or zero
- Return error if category cannot be determined
- Return error if description is empty

## Examples

### Valid Input
```
I spent 500 rupees on lunch at McDonald's yesterday
```
Output:
```json
{
  "amount": 500.0,
  "currency": "PKR",
  "category": "food",
  "description": "lunch at McDonald's",
  "date": "2026-03-09T12:34:56"
}
```

### Valid Input with Specific Date
```
Paid 2000 for groceries at Hyperstar on 10/03/2026
```
Output:
```json
{
  "amount": 2000.0,
  "currency": "PKR",
  "category": "food",
  "description": "groceries at Hyperstar",
  "date": "2026-03-10T12:34:56"
}
```

### Valid Input with Time
```
Transportation cost for Uber ride was 800 PKR at 8:30 PM
```
Output:
```json
{
  "amount": 800.0,
  "currency": "PKR",
  "category": "transport",
  "description": "Uber ride",
  "date": "2026-03-10T20:30:00"
}
```

### Invalid Input (no amount)
```
I had lunch at McDonald's yesterday
```
Output: Error - "Amount not found in input"

### Invalid Input (no category)
```
Spent 1000 on something
```
Output: Error - "Category could not be determined"

## Testing
Test with various input formats:
1. Different languages (Urdu, English)
2. Different currencies
3. Relative dates
4. Missing information
5. Edge cases (large amounts, decimals)