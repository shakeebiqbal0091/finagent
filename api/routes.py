from datetime import datetime, date
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Request  # pyright: ignore[reportMissingImports]
from fastapi.responses import JSONResponse, HTMLResponse  # pyright: ignore[reportMissingImports]
from fastapi.staticfiles import StaticFiles  # pyright: ignore[reportMissingImports]
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
import json
import pandas as pd  # pyright: ignore[reportMissingImports]
import io

from models.transaction import Transaction
from models.budget import Budget
from models.savings_goal import SavingsGoal
from models.conversation import Conversation
from database import get_db
from agents.orchestrator import orchestrator_agent

router = APIRouter()

# Pydantic models for request/response validation
class ChatMessage(BaseModel):
    user_id: str = Field(..., description="User ID for conversation tracking")
    message: str = Field(..., min_length=1, description="Message to send to the agent")

class TransactionCreate(BaseModel):
    user_id: str = Field(..., description="User ID for transaction")
    amount: float = Field(..., gt=0, description="Transaction amount in PKR")
    currency: str = Field("PKR", description="Currency code (default: PKR)")
    category: str = Field(..., description="Transaction category")
    description: str = Field(..., min_length=1, description="Transaction description")
    date: Optional[datetime] = Field(None, description="Transaction date (default: current time)")

class BudgetCreate(BaseModel):
    user_id: str = Field(..., description="User ID for budget")
    category: str = Field(..., description="Budget category")
    monthly_limit: float = Field(..., gt=0, description="Monthly budget limit in PKR")
    currency: str = Field("PKR", description="Currency code (default: PKR)")

class SavingsGoalCreate(BaseModel):
    user_id: str = Field(..., description="User ID for savings goal")
    goal_name: str = Field(..., min_length=1, description="Name of the savings goal")
    target_amount: float = Field(..., gt=0, description="Target amount in PKR")
    saved_amount: float = Field(0, ge=0, description="Amount already saved (default: 0)")
    deadline: Optional[date] = Field(None, description="Goal deadline (optional)")
    currency: str = Field("PKR", description="Currency code (default: PKR)")

class ReportRequest(BaseModel):
    user_id: str = Field(..., description="User ID for report")
    period: str = Field("monthly", description="Report period: 'weekly' or 'monthly'")

# Chat endpoint - main interaction point
@router.post("/chat")
async def chat_with_agent(chat_message: ChatMessage, db: Session = Depends(get_db)):
    """Send message to the orchestrator agent for processing"""
    try:
        # Process message through orchestrator
        result = await orchestrator_agent.route_message(chat_message.user_id, chat_message.message)

        # Save conversation to database
        await orchestrator_agent.save_conversation(
            chat_message.user_id,
            chat_message.message,
            result.get("response", ""),
            result.get("agent", "orchestrator")
        )

        return JSONResponse(
            content=result,
            status_code=200
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat message: {str(e)}")

# Transaction endpoints
@router.post("/transactions")
async def create_transaction(transaction: TransactionCreate, db: Session = Depends(get_db)):
    """Manually add a transaction"""
    try:
        # Validate category
        valid_categories = ["food", "transport", "rent", "education", "health", "entertainment", "savings", "other"]
        if transaction.category not in valid_categories:
            raise HTTPException(status_code=400, detail=f"Invalid category. Must be one of: {', '.join(valid_categories)}")

        # Create transaction
        new_transaction = Transaction(
            user_id=transaction.user_id,
            amount=transaction.amount,
            currency=transaction.currency,
            category=transaction.category,
            description=transaction.description,
            date=transaction.date or datetime.utcnow()
        )
        db.add(new_transaction)
        db.commit()
        db.refresh(new_transaction)

        return JSONResponse(
            content={
                "message": "Transaction created successfully",
                "transaction": {
                    "id": new_transaction.id,
                    "user_id": new_transaction.user_id,
                    "amount": new_transaction.amount,
                    "currency": new_transaction.currency,
                    "category": new_transaction.category,
                    "description": new_transaction.description,
                    "date": new_transaction.date.isoformat(),
                    "created_at": new_transaction.created_at.isoformat()
                }
            },
            status_code=201
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error creating transaction: {str(e)}")

@router.get("/transactions/{user_id}")
async def get_transactions(user_id: str, db: Session = Depends(get_db)):
    """Get all transactions for a user"""
    try:
        transactions = db.query(Transaction).filter(Transaction.user_id == user_id).all()

        return JSONResponse(
            content={
                "user_id": user_id,
                "transactions": [{
                    "id": t.id,
                    "user_id": t.user_id,
                    "amount": t.amount,
                    "currency": t.currency,
                    "category": t.category,
                    "description": t.description,
                    "date": t.date.isoformat(),
                    "created_at": t.created_at.isoformat()
                } for t in transactions]
            },
            status_code=200
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving transactions: {str(e)}")

# Report endpoint
@router.get("/report/{user_id}")
async def get_report(user_id: str, db: Session = Depends(get_db)):
    """Get spending report for a user"""
    try:
        # Get current month's transactions
        today = datetime.utcnow()
        start_date = today.replace(day=1)
        transactions = db.query(Transaction).filter(
            Transaction.user_id == user_id,
            Transaction.date >= start_date
        ).all()

        if not transactions:
            return JSONResponse(
                content={
                    "user_id": user_id,
                    "period": "monthly",
                    "total_spent": 0,
                    "num_transactions": 0,
                    "category_breakdown": {},
                    "narrative": "No transactions found for this month.",
                    "message": "No transactions found for this month"
                },
                status_code=200
            )

        # Aggregate by category
        category_totals = {}
        for transaction in transactions:
            category = transaction.category
            if category not in category_totals:
                category_totals[category] = 0
            category_totals[category] += transaction.amount

        # Calculate totals
        total_spent = sum(category_totals.values())
        num_transactions = len(transactions)
        average_per_transaction = total_spent / num_transactions if num_transactions > 0 else 0

        # Generate narrative
        narrative = generate_narrative(category_totals, total_spent, "monthly")

        # Generate chart data
        chart_data = generate_chart_data(category_totals)

        return JSONResponse(
            content={
                "user_id": user_id,
                "period": "monthly",
                "total_spent": total_spent,
                "num_transactions": num_transactions,
                "average_per_transaction": average_per_transaction,
                "category_breakdown": category_totals,
                "narrative": narrative,
                "chart_data": chart_data,
                "message": "Monthly spending report generated successfully"
            },
            status_code=200
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating report: {str(e)}")

# Budget endpoints
@router.post("/budget")
async def create_budget(budget: BudgetCreate, db: Session = Depends(get_db)):
    """Set a budget for a category"""
    try:
        # Validate category
        valid_categories = ["food", "transport", "rent", "education", "health", "entertainment", "savings", "other"]
        if budget.category not in valid_categories:
            raise HTTPException(status_code=400, detail=f"Invalid category. Must be one of: {', '.join(valid_categories)}")

        # Create budget
        new_budget = Budget(
            user_id=budget.user_id,
            category=budget.category,
            monthly_limit=budget.monthly_limit,
            currency=budget.currency
        )
        db.add(new_budget)
        db.commit()
        db.refresh(new_budget)

        return JSONResponse(
            content={
                "message": "Budget created successfully",
                "budget": {
                    "id": new_budget.id,
                    "user_id": new_budget.user_id,
                    "category": new_budget.category,
                    "monthly_limit": new_budget.monthly_limit,
                    "currency": new_budget.currency,
                    "created_at": new_budget.created_at.isoformat()
                }
            },
            status_code=201
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error creating budget: {str(e)}")

@router.get("/budget/{user_id}")
async def get_budgets(user_id: str, db: Session = Depends(get_db)):
    """Get all budgets for a user"""
    try:
        budgets = db.query(Budget).filter(Budget.user_id == user_id).all()

        return JSONResponse(
            content={
                "user_id": user_id,
                "budgets": [{
                    "id": b.id,
                    "user_id": b.user_id,
                    "category": b.category,
                    "monthly_limit": b.monthly_limit,
                    "currency": b.currency,
                    "created_at": b.created_at.isoformat()
                } for b in budgets]
            },
            status_code=200
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving budgets: {str(e)}")

# Savings goal endpoints
@router.post("/goals")
async def create_goal(goal: SavingsGoalCreate, db: Session = Depends(get_db)):
    """Create a savings goal"""
    try:
        # Create savings goal
        new_goal = SavingsGoal(
            user_id=goal.user_id,
            goal_name=goal.goal_name,
            target_amount=goal.target_amount,
            saved_amount=goal.saved_amount,
            deadline=goal.deadline,
            currency=goal.currency
        )
        db.add(new_goal)
        db.commit()
        db.refresh(new_goal)

        return JSONResponse(
            content={
                "message": "Savings goal created successfully",
                "goal": {
                    "id": new_goal.id,
                    "user_id": new_goal.user_id,
                    "goal_name": new_goal.goal_name,
                    "target_amount": new_goal.target_amount,
                    "saved_amount": new_goal.saved_amount,
                    "deadline": new_goal.deadline.isoformat() if new_goal.deadline else None,
                    "currency": new_goal.currency,
                    "created_at": new_goal.created_at.isoformat()
                }
            },
            status_code=201
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error creating savings goal: {str(e)}")

@router.get("/goals/{user_id}")
async def get_goals(user_id: str, db: Session = Depends(get_db)):
    """Get all savings goals for a user"""
    try:
        goals = db.query(SavingsGoal).filter(SavingsGoal.user_id == user_id).all()

        return JSONResponse(
            content={
                "user_id": user_id,
                "goals": [{
                    "id": g.id,
                    "user_id": g.user_id,
                    "goal_name": g.goal_name,
                    "target_amount": g.target_amount,
                    "saved_amount": g.saved_amount,
                    "deadline": g.deadline.isoformat() if g.deadline else None,
                    "currency": g.currency,
                    "created_at": g.created_at.isoformat()
                } for g in goals]
            },
            status_code=200
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving savings goals: {str(e)}")

# CSV import endpoint
@router.post("/import/csv")
async def import_csv(file: UploadFile = File(...), user_id: str = "default"):
    """Import CSV bank statement"""
    try:
        # Read CSV file
        contents = await file.read()
        df = pd.read_csv(io.StringIO(contents.decode('utf-8')))

        # Validate required columns
        required_columns = ['date', 'description', 'amount', 'type']
        if not all(col in df.columns for col in required_columns):
            raise HTTPException(
                status_code=400,
                detail=f"CSV must contain columns: {', '.join(required_columns)}"
            )

        # Process each row
        transactions = []
        for _, row in df.iterrows():
            try:
                # Parse date
                transaction_date = pd.to_datetime(row['date'])

                # Determine amount (debit/credit)
                amount = float(row['amount'])
                if row['type'].lower() in ['debit', 'withdrawal']:
                    amount = -abs(amount)
                else:
                    amount = abs(amount)

                # Determine category (basic logic)
                category = "other"
                description_lower = str(row['description']).lower()
                if "food" in description_lower or "restaurant" in description_lower:
                    category = "food"
                elif "fuel" in description_lower or "petrol" in description_lower:
                    category = "transport"
                elif "rent" in description_lower:
                    category = "rent"
                elif "education" in description_lower or "books" in description_lower:
                    category = "education"

                transactions.append({
                    'user_id': user_id,
                    'amount': amount,
                    'currency': 'PKR',
                    'category': category,
                    'description': str(row['description']),
                    'date': transaction_date
                })
            except Exception as e:
                # Skip invalid rows
                print(f"Skipping row {row}: {e}")
                continue

        # Save transactions to database
        db = next(get_db())
        for txn_data in transactions:
            txn = Transaction(**txn_data)
            db.add(txn)
        db.commit()

        return JSONResponse(
            content={
                "message": f"Successfully imported {len(transactions)} transactions",
                "imported_count": len(transactions),
                "total_rows": len(df)
            },
            status_code=200
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error importing CSV: {str(e)}")

# Health check endpoint
@router.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        db = next(get_db())
        db.execute("SELECT 1")  # Test database connection
        return JSONResponse(
            content={
                "status": "healthy",
                "service": "FinAgent",
                "timestamp": datetime.utcnow().isoformat(),
                "database": "connected",
                "agents": ["orchestrator", "expense", "report", "advisor", "alert"]
            },
            status_code=200
        )
    except Exception as e:
        return JSONResponse(
            content={
                "status": "unhealthy",
                "service": "FinAgent",
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e)
            },
            status_code=503
        )

# Helper functions for report generation
def generate_narrative(category_totals: Dict[str, float], total_spent: float, period: str) -> str:
    """Generate a narrative summary"""
    categories = sorted(category_totals.items(), key=lambda x: x[1], reverse=True)

    narrative = f"This {period} you spent {total_spent:.0f} PKR on {len(categories)} categories."

    if categories:
        narrative += "\nThe biggest categories were:"
        for category, amount in categories[:3]:
            percentage = (amount / total_spent) * 100
            narrative += f"\n- {category.capitalize()}: {amount:.0f} PKR ({percentage:.1f}%)"

    return narrative

def generate_chart_data(category_totals: Dict[str, float]) -> Dict[str, Any]:
    """Generate data for charts"""
    categories = list(category_totals.keys())
    values = list(category_totals.values())
    labels = [cat.capitalize() for cat in categories]

    return {
        "bar_chart": {
            "categories": categories,
            "values": values,
            "labels": labels
        },
        "pie_chart": {
            "categories": categories,
            "values": values,
            "percentages": [
                (value / sum(values)) * 100 for value in values
            ]
        }
    }