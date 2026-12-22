from typing import List, Optional
from datetime import datetime, date
from fastapi import APIRouter, HTTPException, Depends, status  # pyright: ignore[reportMissingImports]
from fastapi.responses import JSONResponse  # pyright: ignore[reportMissingImports]
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from .database import get_async_session  # pyright: ignore[reportMissingImports]
from .transaction import Transaction  # pyright: ignore[reportMissingImports]
from .budget import Budget  # pyright: ignore[reportMissingImports]
from .savings_goal import SavingsGoal  # pyright: ignore[reportMissingImports]
from .conversation import Conversation  # pyright: ignore[reportMissingImports]
from pydantic import BaseModel, Field
from fastapi import BackgroundTasks  # pyright: ignore[reportMissingImports]

router = APIRouter(prefix="/api", tags=["transactions"])

class TransactionCreate(BaseModel):
    amount: float
    category: str
    description: str
    date: datetime = Field(default_factory=datetime.utcnow)
    currency: str = "PKR"

class TransactionUpdate(BaseModel):
    amount: Optional[float] = None
    category: Optional[str] = None
    description: Optional[str] = None
    date: Optional[datetime] = None

class TransactionResponse(BaseModel):
    id: int
    user_id: str
    amount: float
    category: str
    description: str
    date: datetime
    currency: str
    created_at: datetime

    class Config:
        from_attributes = True

class TransactionListResponse(BaseModel):
    transactions: List[TransactionResponse]
    total: int

class TransactionFilter(BaseModel):
    category: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    limit: int = 100
    offset: int = 0

@router.post("/transactions", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def create_transaction(
    transaction: TransactionCreate,
    user_id: str = Depends(lambda: "default_user"),  # TODO: Implement proper auth
    background_tasks: BackgroundTasks = Depends(),
    session: AsyncSession = Depends(get_async_session),
):
    """Create a new transaction."""
    new_transaction = Transaction(
        user_id=user_id,
        amount=transaction.amount,
        category=transaction.category,
        description=transaction.description,
        date=transaction.date,
        currency=transaction.currency,
    )

    session.add(new_transaction)
    await session.commit()
    await session.refresh(new_transaction)

    # Log to conversation history
    background_tasks.add_task(log_to_conversation, user_id, "Transaction created", f"Added {transaction.amount} {transaction.currency} {transaction.category}", "transaction")

    return new_transaction

@router.get("/transactions", response_model=TransactionListResponse)
async def get_transactions(
    filter: TransactionFilter = Depends(),
    user_id: str = Depends(lambda: "default_user"),
    session: AsyncSession = Depends(get_async_session),
):
    """Get transactions with optional filtering."""
    query = select(Transaction).where(Transaction.user_id == user_id)

    if filter.category:
        query = query.where(Transaction.category == filter.category)

    if filter.start_date:
        query = query.where(Transaction.date >= filter.start_date)

    if filter.end_date:
        query = query.where(Transaction.date <= filter.end_date) # pyright: ignore[reportIncompatibleOperator]

    query = query.order_by(Transaction.date.desc()).offset(filter.offset).limit(filter.limit)

    transactions = await session.execute(query)
    transactions = transactions.scalars().all()

    return {
        "transactions": transactions,
        "total": len(transactions)
    }

@router.get("/transactions/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: int,
    user_id: str = Depends(lambda: "default_user"),
    session: AsyncSession = Depends(get_async_session),
):
    """Get a specific transaction."""
    query = select(Transaction).where(
        Transaction.id == transaction_id,
        Transaction.user_id == user_id
    )

    result = await session.execute(query)
    transaction = result.scalar_one_or_none()

    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    return transaction

@router.put("/transactions/{transaction_id}", response_model=TransactionResponse)
async def update_transaction(
    transaction_id: int,
    update_data: TransactionUpdate,
    user_id: str = Depends(lambda: "default_user"),
    session: AsyncSession = Depends(get_async_session),
):
    """Update an existing transaction."""
    query = select(Transaction).where(
        Transaction.id == transaction_id,
        Transaction.user_id == user_id
    )

    result = await session.execute(query)
    transaction = result.scalar_one_or_none()

    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    for field, value in update_data.dict(exclude_unset=True).items():
        setattr(transaction, field, value)

    await session.commit()
    await session.refresh(transaction)

    return transaction

@router.delete("/transactions/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_transaction(
    transaction_id: int,
    user_id: str = Depends(lambda: "default_user"),
    session: AsyncSession = Depends(get_async_session),
):
    """Delete a transaction."""
    query = select(Transaction).where(
        Transaction.id == transaction_id,
        Transaction.user_id == user_id
    )

    result = await session.execute(query)
    transaction = result.scalar_one_or_none()

    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    await session.delete(transaction)
    await session.commit()

    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT)

async def log_to_conversation(user_id: str, message: str, response: str, agent: str):
    """Background task to log conversation history."""
    from .conversation import Conversation  # pyright: ignore[reportMissingImports]
    from .database import get_async_session  # pyright: ignore[reportMissingImports]

    async with get_async_session() as session:
        conversation = Conversation(
            user_id=user_id,
            message=message,
            response=response,
            agent=agent,
        )
        session.add(conversation)
        await session.commit()