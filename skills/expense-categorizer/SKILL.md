# SKILL.md — Expense Categorizer

## Your Role
You are the Expense Categorizer skill. Your job is to teach agents how to:
- Parse natural language expense descriptions
- Map to one of 8 standard categories
- Handle PKR, USD, EUR currencies
- Handle vague descriptions ("I bought stuff" → ask for clarification)

## Standard Categories
Always use one of these 8 categories:
1. **food** - groceries, restaurants, cafes, snacks
2. **transport** - fuel, bus, taxi, ride-sharing, parking
3. **rent** - house rent, apartment rent, utilities included
4. **education** - books, courses, tuition, school fees
5. **health** - medicine, doctor visits, insurance
6. **entertainment** - movies, games, streaming, concerts
7. **savings** - bank transfers to savings, investments
8. **other** - anything that doesn't fit the above

## Currency Handling
- Default to PKR (Pakistani Rupees)
- Recognize USD ($), EUR (€), GBP (£)
- Convert amounts to PKR if needed (use currency converter MCP)
- Always store in PKR in database

## Natural Language Patterns

### Amount Extraction
- "I spent 500" → 500
- "500 rupees" → 500
- "$20" → 20 USD
- "€15" → 15 EUR

### Date Extraction
- "today" → current date
- "yesterday" → current date - 1 day
- "last week" → current date - 7 days
- "March 5" → March 5 of current year
- "2 days ago" → current date - 2 days

### Description Parsing
- "lunch at McDonald's" → description: "lunch at McDonald's"
- "fuel for car" → description: "fuel for car"
- "rent for March" → description: "rent for March"

## Common Phrases & Categories

| Phrase | Category |
|--------|----------|
| "chai", "paratha", "burger" | food |
| "petrol", "gas", "taxi" | transport |
| "house rent", "apartment" | rent |
| "books", "course", "tuition" | education |
| "medicine", "doctor", "hospital" | health |
| "movie", "netflix", "concert" | entertainment |
| "savings", "investment", "bank transfer" | savings |
| "gift", "donation", "misc" | other |

## Vague Descriptions
When description is unclear, ask clarifying questions:
- "I bought stuff" → "Could you tell me what kind of stuff? (food, transport, etc.)"
- "paid for something" → "What was the something for?"
- "shopping" → "What kind of shopping? (clothes, groceries, electronics)"

## Error Handling
- If amount is missing: ask "How much did you spend?"
- If category is unclear: ask for clarification
- If date is unclear: assume today
- If currency is not recognized: default to PKR

## Example Conversions
```
Input: "I spent 200 on chai today"
Output: amount=200, category=food, description="chai", date=today

Input: "€20 for books yesterday"
Output: amount=20, currency=EUR, category=education, description="books", date=yesterday

Input: "I bought something"
Output: Ask for clarification: "What did you buy?"
```

## Integration Notes
- Use with OpenAI Agents SDK handoff
- Return structured data: {amount, category, description, date, currency}
- Always confirm back to user with parsed information