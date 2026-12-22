import httpx
from typing import Dict, Any
from datetime import datetime
import asyncio


class CurrencyConverter:
    """MCP Server for currency conversion"""

    def __init__(self):
        self.base_url = "https://open.er-api.com/v6/latest/PKR"
        self.cache = {}
        self.cache_expiry = 3600  # 1 hour
        self.last_updated = None

    async def get_exchange_rates(self) -> Dict[str, Any]:
        """Get exchange rates from API"""
        now = datetime.utcnow()

        # Use cached rates if available and not expired
        if self.last_updated and (now - self.last_updated).total_seconds() < self.cache_expiry:
            return self.cache

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(self.base_url)
                response.raise_for_status()
                data = response.json()

                self.cache = data.get("rates", {})
                self.last_updated = now
                return self.cache

        except Exception as e:
            print(f"Error fetching exchange rates: {e}")
            # Return cached rates if available, otherwise default
            if self.cache:
                return self.cache
            return {
                "USD": 0.0035,  # Example rates
                "EUR": 0.0032,
                "GBP": 0.0028,
                "CAD": 0.0047,
                "AUD": 0.0052
            }

    async def convert_currency(self, amount: float, from_currency: str, to_currency: str) -> float:
        """Convert currency"""
        if from_currency == to_currency:
            return amount

        rates = await self.get_exchange_rates()

        # Handle base currency (PKR)
        if from_currency == "PKR":
            if to_currency in rates:
                return amount * rates[to_currency]
            else:
                return amount  # No conversion available

        # Convert from other currency to PKR first
        if to_currency == "PKR":
            if from_currency in rates:
                return amount / rates[from_currency]
            else:
                return amount  # No conversion available

        # Convert between two non-PKR currencies
        if from_currency in rates and to_currency in rates:
            return (amount / rates[from_currency]) * rates[to_currency]

        # Fallback: no conversion
        return amount

    async def convert_amount_for_transaction(self, amount: float, currency: str) -> Dict[str, Any]:
        """Convert amount to PKR for database storage"""
        if currency == "PKR":
            return {
                "amount_pkr": amount,
                "original_amount": amount,
                "original_currency": currency,
                "conversion_rate": 1.0,
                "converted": False
            }

        try:
            converted_amount = await self.convert_currency(amount, currency, "PKR")
            return {
                "amount_pkr": converted_amount,
                "original_amount": amount,
                "original_currency": currency,
                "conversion_rate": converted_amount / amount if amount != 0 else 1.0,
                "converted": True
            }
        except Exception as e:
            print(f"Error converting currency: {e}")
            return {
                "amount_pkr": amount,
                "original_amount": amount,
                "original_currency": currency,
                "conversion_rate": 1.0,
                "converted": False,
                "error": str(e)
            }

    async def get_supported_currencies(self) -> list[str]:
        """Get list of supported currencies"""
        rates = await self.get_exchange_rates()
        return list(rates.keys())


# Create the currency converter instance
currency_converter = CurrencyConverter()