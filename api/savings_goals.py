from typing import List, Optional
from datetime import datetime, date
from fastapi import APIRouter, HTTPException, Depends, status  # pyright: ignore[reportMissingImports]
from fastapi.responses import JSONResponse  # pyright: ignore[reportMissingImports]
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from .database import get_async_session  # pyright: ignore[reportMissingImports]
from .savings_goal import SavingsGoal  # pyright: ignore[reportMissingImports]
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api", tags=["savings-goals"])

class SavingsGoalCreate(BaseModel):
    goal_name: str
    target_amount: float
    saved_amount: float = 0
    deadline: Optional[date] = None
    currency: str = "PKR"

class SavingsGoalUpdate(BaseModel):
    goal_name: Optional[str] = None
    target_amount: Optional[float] = None
    saved_amount: Optional[float] = None
    deadline: Optional[date] = None

class SavingsGoalResponse(BaseModel):
    id: int
    user_id: str
    goal_name: str
    target_amount: float
    saved_amount: float
    deadline: Optional[date]
    currency: str
    created_at: datetime

    class Config:
        from_attributes = True

class SavingsGoalListResponse(BaseModel):
    savings_goals: List[SavingsGoalResponse]
    total: int

class SavingsGoalProgressResponse(BaseModel):
    id: int
    goal_name: str
    target_amount: float
    saved_amount: float
    progress_percentage: float
    days_remaining: Optional[int]
    is_completed: bool

@router.post("/savings-goals", response_model=SavingsGoalResponse, status_code=status.HTTP_201_CREATED)
async def create_savings_goal(
    savings_goal: SavingsGoalCreate,
    user_id: str = Depends(lambda: "default_user"),
    session: AsyncSession = Depends(get_async_session),
):
    """Create a new savings goal."""
    new_goal = SavingsGoal(
        user_id=user_id,
        goal_name=savings_goal.goal_name,
        target_amount=savings_goal.target_amount,
        saved_amount=savings_goal.saved_amount,
        deadline=savings_goal.deadline,
        currency=savings_goal.currency,
    )

    session.add(new_goal)
    await session.commit()
    await session.refresh(new_goal)

    return new_goal

@router.get("/savings-goals", response_model=SavingsGoalListResponse)
async def get_savings_goals(
    user_id: str = Depends(lambda: "default_user"),
    session: AsyncSession = Depends(get_async_session),
):
    """Get all savings goals for a user."""
    query = select(SavingsGoal).where(SavingsGoal.user_id == user_id).order_by(SavingsGoal.created_at.desc())
    goals = await session.execute(query)
    goals = goals.scalars().all()

    return {
        "savings_goals": goals,
        "total": len(goals)
    }

@router.get("/savings-goals/{goal_id}", response_model=SavingsGoalResponse)
async def get_savings_goal(
    goal_id: int,
    user_id: str = Depends(lambda: "default_user"),
    session: AsyncSession = Depends(get_async_session),
):
    """Get a specific savings goal."""
    query = select(SavingsGoal).where(
        SavingsGoal.id == goal_id,
        SavingsGoal.user_id == user_id
    )

    result = await session.execute(query)
    goal = result.scalar_one_or_none()

    if not goal:
        raise HTTPException(status_code=404, detail="Savings goal not found")

    return goal

@router.put("/savings-goals/{goal_id}", response_model=SavingsGoalResponse)
async def update_savings_goal(
    goal_id: int,
    update_data: SavingsGoalUpdate,
    user_id: str = Depends(lambda: "default_user"),
    session: AsyncSession = Depends(get_async_session),
):
    """Update an existing savings goal."""
    query = select(SavingsGoal).where(
        SavingsGoal.id == goal_id,
        SavingsGoal.user_id == user_id
    )

    result = await session.execute(query)
    goal = result.scalar_one_or_none()

    if not goal:
        raise HTTPException(status_code=404, detail="Savings goal not found")

    for field, value in update_data.dict(exclude_unset=True).items():
        setattr(goal, field, value)

    await session.commit()
    await session.refresh(goal)

    return goal

@router.delete("/savings-goals/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_savings_goal(
    goal_id: int,
    user_id: str = Depends(lambda: "default_user"),
    session: AsyncSession = Depends(get_async_session),
):
    """Delete a savings goal."""
    query = select(SavingsGoal).where(
        SavingsGoal.id == goal_id,
        SavingsGoal.user_id == user_id
    )

    result = await session.execute(query)
    goal = result.scalar_one_or_none()

    if not goal:
        raise HTTPException(status_code=404, detail="Savings goal not found")

    await session.delete(goal)
    await session.commit()

    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT)

@router.get("/savings-goals/progress", response_model=List[SavingsGoalProgressResponse])
async def get_savings_progress(
    user_id: str = Depends(lambda: "default_user"),
    session: AsyncSession = Depends(get_async_session),
):
    """Get progress for all savings goals."""
    query = select(SavingsGoal).where(SavingsGoal.user_id == user_id).order_by(SavingsGoal.created_at.desc())
    goals = await session.execute(query)
    goals = goals.scalars().all()

    progress_list = []
    today = date.today()

    for goal in goals:
        progress_percentage = (goal.saved_amount / goal.target_amount) * 100 if goal.target_amount > 0 else 0
        days_remaining = None
        is_completed = goal.saved_amount >= goal.target_amount

        if goal.deadline and not is_completed:
            days_remaining = (goal.deadline - today).days

        progress_list.append({
            "id": goal.id,
            "goal_name": goal.goal_name,
            "target_amount": goal.target_amount,
            "saved_amount": goal.saved_amount,
            "progress_percentage": progress_percentage,
            "days_remaining": days_remaining,
            "is_completed": is_completed
        })

    return progress_list

@router.post("/savings-goals/{goal_id}/contribute")
async def contribute_to_goal(
    goal_id: int,
    amount: float,
    user_id: str = Depends(lambda: "default_user"),
    session: AsyncSession = Depends(get_async_session),
):
    """Contribute to a savings goal."""
    query = select(SavingsGoal).where(
        SavingsGoal.id == goal_id,
        SavingsGoal.user_id == user_id
    )

    result = await session.execute(query)
    goal = result.scalar_one_or_none()

    if not goal:
        raise HTTPException(status_code=404, detail="Savings goal not found")

    if amount <= 0:
        raise HTTPException(status_code=400, detail="Contribution amount must be positive")

    goal.saved_amount += amount
    await session.commit()
    await session.refresh(goal)

    return {
        "message": f"Successfully contributed {amount} {goal.currency} to {goal.goal_name}",
        "new_total": goal.saved_amount,
        "progress_percentage": (goal.saved_amount / goal.target_amount) * 100 if goal.target_amount > 0 else 0
    }