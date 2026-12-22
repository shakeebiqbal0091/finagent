"""
Expense Categorizer skill implementation.

Parses natural language expense descriptions and maps to one of 8 standard categories.
Handles PKR, USD, EUR currencies and provides structured expense data.
"""

import re
from datetime import datetime, timedelta
from typing import Dict, Optional


CURRENCY_PATTERNS = {
    'PKR': r'\b(?<!\$)\d+(?:,\d{3})*(?:\.\d{2})?\b(?=\s*(?:rupees?|rs|pkr|paisa)?\b)',
    'USD': r'\$\s*\d+(?:,\d{3})*(?:\.\d{2})?',
    'EUR': r'\u20ac\s*\d+(?:,\d{3})*(?:\.\d{2})?',
    'GBP': r'\u00a3\s*\d+(?:,\d{3})*(?:\.\d{2})?'
}

CATEGORY_KEYWORDS = {
    'food': ['chai', 'paratha', 'burger', 'pizza', 'biryani', 'lunch', 'dinner', 'breakfast', 'coffee', 'tea', 'snacks', 'groceries', 'supermarket'],
    'transport': ['fuel', 'petrol', 'gas', 'taxi', 'uber', 'careem', 'bus', 'train', 'metro', 'rickshaw', 'bike', 'car'],
    'rent': ['house rent', 'apartment', 'flat', 'room', 'hostel', 'accommodation'],
    'education': ['books', 'course', 'tuition', 'fee', 'school', 'college', 'university', 'stationary', 'notebook'],
    'health': ['medicine', 'doctor', 'hospital', 'clinic', 'pharmacy', 'health', 'dawa'],
    'entertainment': ['movie', 'netflix', 'concert', 'game', 'play', 'sport', 'fun', 'entertainment'],
    'savings': ['savings', 'investment', 'bank transfer', 'fixed deposit', 'mutual fund'],
    'other': ['gift', 'donation', 'misc', 'other', 'shopping', 'clothes', 'electronics']
}

DATE_KEYWORDS = {
    'today': 0,
    'yesterday': -1,
    'tomorrow': 1,
    'week': -7,
    'month': -30
}


def extract_amount(message: str) -> Optional[float]:
    """Extract amount and currency from message."""
    # Try to find currency patterns
    for currency, pattern in CURRENCY_PATTERNS.items():
        match = re.search(pattern, message, re.IGNORECASE)
        if match:
            amount_str = match.group().replace(',', '').replace('$', '').replace('€', '').replace('£', '')
            try:
                amount = float(amount_str)
                return {'amount': amount, 'currency': currency}
            except ValueError:
                continue

    # Try to find plain numbers
    numbers = re.findall(r'\b\d+(?:,\d{3})*(?:\.\d{2})?\b', message)
    if numbers:
        # Take the largest number as amount
        try:
            amount = float(numbers[-1].replace(',', ''))
            return {'amount': amount, 'currency': 'PKR'}
        except ValueError:
            return None

    return None


def extract_date(message: str) -> Optional[datetime]:
    """Extract date from message."""
    # Check for specific date formats
    date_patterns = [
        (r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b', lambda m: datetime.strptime(m, '%d/%m/%Y') if '/' in m else datetime.strptime(m, '%d-%m-%Y')),
        (r'\b\d{1,2}\s+(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{4}\b', lambda m: datetime.strptime(m, '%d %B %Y')),
        (r'\bjanuary|february|march|april|may|june|july|august|september|october|november|december\b', lambda m: datetime.strptime(m, '%B')),
    ]

    for pattern, parser in date_patterns:
        match = re.search(pattern, message, re.IGNORECASE)
        if match:
            date_str = match.group()
            try:
                return parser(date_str)
            except ValueError:
                continue

    # Check for relative dates
    for keyword, days in DATE_KEYWORDS.items():
        if keyword in message.lower():
            return datetime.now() + timedelta(days=days)

    # Default to today
    return datetime.now()


def extract_description(message: str) -> str:
    """Extract description from message."""
    # Remove amount and date information
    cleaned = message

    # Remove currency patterns
    for pattern in CURRENCY_PATTERNS.values():
        cleaned = re.sub(pattern, '', cleaned, flags=re.IGNORECASE)

    # Remove numbers that might be amounts
    cleaned = re.sub(r'\b\d+(?:,\d{3})*(?:\.\d{2})?\b', '', cleaned)

    # Remove date patterns
    cleaned = re.sub(r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b', '', cleaned)
    cleaned = re.sub(r'\b\d{1,2}\s+(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{4}\b', '', cleaned, flags=re.IGNORECASE)

    # Remove common time words
    cleaned = re.sub(r'\b(today|yesterday|tomorrow|week|month|year)\b', '', cleaned, flags=re.IGNORECASE)

    # Clean up whitespace
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()

    return cleaned if cleaned else message


def determine_category(message: str) -> str:
    """Determine category from message content."""
    message_lower = message.lower()

    # Check for specific category keywords
    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in message_lower:
                return category

    # Default to 'other' if no keywords found
    return 'other'


def categorize_expense(message: str) -> Dict:
    """
    Main function to categorize expense from natural language message.

    Returns structured data: {amount, category, description, date, currency}
    """
    # Extract amount first
    amount_data = extract_amount(message)
    if not amount_data:
        raise ValueError("Could not extract amount from message")

    # Extract date
    expense_date = extract_date(message)

    # Extract description
    description = extract_description(message)
    if not description:
        description = "Expense"

    # Determine category
    category = determine_category(message)

    # If description is vague, try to make it more specific
    if category == 'other' and 'shopping' in description.lower():
        category = 'other'  # Keep as other but note it's shopping

    return {
        'amount': amount_data['amount'],
        'currency': amount_data['currency'],
        'category': category,
        'description': description.strip(),
        'date': expense_date.date() if expense_date else datetime.now().date()
    }


def ask_for_clarification(message: str) -> Optional[str]:
    """Determine if we need to ask for clarification."""
    message_lower = message.lower()

    vague_phrases = [
        'i bought', 'i paid', 'i spent', 'i purchased', 'i bought something',
        'paid for something', 'bought stuff', 'shopping', 'bought things'
    ]

    for phrase in vague_phrases:
        if phrase in message_lower:
            return "What kind of expense was it? (food, transport, rent, etc.)"

    return None


# Example usage:
if __name__ == "__main__":
    test_messages = [
        "I spent 500 rupees on chai today",
        "€20 for books yesterday",
        "I bought something",
        "500 for lunch at McDonald's",
        "Fuel for car - 1500 PKR",
        "Paid 2000 for rent this month"
    ]

    for msg in test_messages:
        try:
            result = categorize_expense(msg)
            print(f"Message: {msg}")
            print(f"Result: {result}")
            print()
        except Exception as e:
            print(f"Message: {msg}")
            print(f"Error: {e}")
            print()