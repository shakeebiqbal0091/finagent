from typing import List, Optional
from datetime import datetime
from sqlalchemy import Transaction
from fastapi import APIRouter, HTTPException, Depends, status  # pyright: ignore[reportMissingImports]
from fastapi.responses import JSONResponse  # pyright: ignore[reportMissingImports]
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from .database import get_async_session  # pyright: ignore[reportMissingImports]
from .models.database import Budget  # pyright: ignore[reportMissingImports]
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api", tags=["budgets"])

class BudgetCreate(BaseModel):
    category: str
    monthly_limit: float
    currency: str = "PKR"

class BudgetUpdate(BaseModel):
    monthly_limit: Optional[float] = None

class BudgetResponse(BaseModel):
    id: int
    user_id: str
    category: str
    monthly_limit: float
    currency: str
    created_at: datetime

    class Config:
        from_attributes = True

class BudgetListResponse(BaseModel):
    budgets: List[BudgetResponse]
    total: int

@router.post("/budgets", response_model=BudgetResponse, status_code=status.HTTP_201_CREATED)
async def create_budget(
    budget: BudgetCreate,
    user_id: str = Depends(lambda: "default_user"),
    session: AsyncSession = Depends(get_async_session),
):
    """Create a new budget."""
    existing_budget = await session.execute(
        select(Budget).where(
            Budget.user_id == user_id,
            Budget.category == budget.category
        )
    )
    existing_budget = existing_budget.scalar_one_or_none()

    if existing_budget:
        raise HTTPException(
            status_code=400,
            detail=f"Budget already exists for category: {budget.category}"
        )

    new_budget = Budget(
        user_id=user_id,
        category=budget.category,
        monthly_limit=budget.monthly_limit,
        currency=budget.currency,
    )

    session.add(new_budget)
    await session.commit()
    await session.refresh(new_budget)

    return new_budget

@router.get("/budgets", response_model=BudgetListResponse)
async def get_budgets(
    user_id: str = Depends(lambda: "default_user"),
    session: AsyncSession = Depends(get_async_session),
):
    """Get all budgets for a user."""
    query = select(Budget).where(Budget.user_id == user_id).order_by(Budget.category)
    budgets = await session.execute(query)
    budgets = budgets.scalars().all()

    return {
        "budgets": budgets,
        "total": len(budgets)
    }

@router.get("/budgets/{category}", response_model=BudgetResponse)
async def get_budget(
    category: str,
    user_id: str = Depends(lambda: "default_user"),
    session: AsyncSession = Depends(get_async_session),
):
    """Get a specific budget."""
    query = select(Budget).where(
        Budget.user_id == user_id,
        Budget.category == category
    )

    result = await session.execute(query)
    budget = result.scalar_one_or_none()

    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")

    return budget

@router.put("/budgets/{category}", response_model=BudgetResponse)
async def update_budget(
    category: str,
    update_data: BudgetUpdate,
    user_id: str = Depends(lambda: "default_user"),
    session: AsyncSession = Depends(get_async_session),
):
    """Update an existing budget."""
    query = select(Budget).where(
        Budget.user_id == user_id,
        Budget.category == category
    )

    result = await session.execute(query)
    budget = result.scalar_one_or_none()

    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")

    for field, value in update_data.dict(exclude_unset=True).items():
        setattr(budget, field, value)

    await session.commit()
    await session.refresh(budget)

    return budget

@router.delete("/budgets/{category}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_budget(
    category: str,
    user_id: str = Depends(lambda: "default_user"),
    session: AsyncSession = Depends(get_async_session),
):
    """Delete a budget."""
    query = select(Budget).where(
        Budget.user_id == user_id,
        Budget.category == category
    )

    result = await session.execute(query)
    budget = result.scalar_one_or_none()

    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")

    await session.delete(budget)
    await session.commit()

    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT)

@router.get("/budgets/{category}/status")
async def get_budget_status(
    category: str,
    user_id: str = Depends(lambda: "default_user"),
    session: AsyncSession = Depends(get_async_session),
):
    """Get budget status with current spending."""
    # Get budget limit
    budget_query = select(Budget).where(
        Budget.user_id == user_id,
        Budget.category == category
    )

    budget_result = await session.execute(budget_query)
    budget = budget_result.scalar_one_or_none()

    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")

    # Calculate current spending for this month
    from datetime import datetime
    now = datetime.now()
    current_month_start = datetime(now.year, now.month, 1)
    current_month_end = datetime(now.year, now.month + 1, 1) if now.month < 12 else datetime(now.year + 1, 1, 1)

    spending_query = select(Transaction).where(
        Transaction.user_id == user_id,
        Transaction.category == category,
        Transaction.date >= current_month_start,
        Transaction.date < current_month_end
    )

    spending_result = await session.execute(spending_query)
    transactions = spending_result.scalars().all()
    total_spent = sum(t.amount for t in transactions)

    return {
        "category": category,
        "monthly_limit": budget.monthly_limit,
        "total_spent": total_spent,
        "remaining": budget.monthly_limit - total_spent,
        "percentage_used": (total_spent / budget.monthly_limit) * 100 if budget.monthly_limit > 0 else 0
    }