"""
SQLModel database models for FinAgent.

Contains all database models for the FinAgent application.
"""

from datetime import datetime, date
from typing import Optional
from sqlmodel import Field, SQLModel  # pyright: ignore[reportMissingImports]


class Transaction(SQLModel, table=True):
    """Model for storing financial transactions."""
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str
    amount: float
    currency: str = "PKR"
    category: str           # food, transport, rent, education, health, entertainment, savings, other
    description: str
    date: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)

    def __repr__(self) -> str:
        return f"Transaction({self.amount} {self.currency} - {self.category}: {self.description})"


class Budget(SQLModel, table=True):
    """Model for storing budget limits per category."""
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str
    category: str
    monthly_limit: float
    currency: str = "PKR"
    created_at: datetime = Field(default_factory=datetime.utcnow)

    def __repr__(self) -> str:
        return f"Budget({self.category}: {self.monthly_limit} {self.currency})"


class SavingsGoal(SQLModel, table=True):
    """Model for tracking savings goals."""
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str
    goal_name: str          # e.g. "Buy a Laptop"
    target_amount: float
    saved_amount: float = 0
    deadline: Optional[date]
    currency: str = "PKR"
    created_at: datetime = Field(default_factory=datetime.utcnow)

    def __repr__(self) -> str:
        return f"SavingsGoal({self.goal_name}: {self.saved_amount}/{self.target_amount} {self.currency})"


class Conversation(SQLModel, table=True):
    """Model for storing conversation history per user."""
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str
    message: str
    response: str
    agent: str              # which agent handled it
    created_at: datetime = Field(default_factory=datetime.utcnow)

    def __repr__(self) -> str:
        return f"Conversation(user_id={self.user_id}, agent={self.agent})"