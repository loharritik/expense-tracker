
import datetime as dt
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from database import get_db, Category
from auth import current_user


router = APIRouter()


# -----------------------------------------
# Expense Request Model
# -----------------------------------------

class Expense(BaseModel):
    name: str = Field(min_length=1)
    amount: float = Field(gt=0)
    currency: Literal["INR", "USD"] = "INR"
    category: Category
    date: dt.date


# -----------------------------------------
# Add New Expense
# -----------------------------------------

@router.post("/expenses")
def add_expense(
    e: Expense,
    user_id: int = Depends(current_user)
):
    db = get_db()

    try:
        cur = db.execute(
            """
            INSERT INTO expenses
            (user_id, name, amount, currency, category, date)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                e.name,
                e.amount,
                e.currency,
                e.category,
                e.date.isoformat()
            )
        )

        db.commit()

        return {
            "message": "Expense added successfully",
            "id": cur.lastrowid
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# -----------------------------------------
# Get All Expenses of Logged-in User
# -----------------------------------------

@router.get("/expenses")
def get_expenses(
    user_id: int = Depends(current_user)
):
    db = get_db()

    try:
        cur = db.execute(
            """
            SELECT
                id,
                name,
                amount,
                currency,
                category,
                date
            FROM expenses
            WHERE user_id = ?
            ORDER BY date DESC, id DESC
            """,
            (user_id,)
        )

        rows = cur.fetchall()

        expense_list = [dict(row) for row in rows]

        return {
            "message": "Expenses retrieved successfully",
            "total_expenses": len(expense_list),
            "expenses": expense_list
        }

    finally:
        db.close()


# -----------------------------------------
# Delete Expense
# -----------------------------------------

@router.delete("/expenses/{expense_id}")
def delete_expense(
    expense_id: int,
    user_id: int = Depends(current_user)
):
    db = get_db()

    try:
        cur = db.execute(
            """
            DELETE FROM expenses
            WHERE id = ? AND user_id = ?
            """,
            (expense_id, user_id)
        )

        db.commit()

        if cur.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Expense not found"
            )

        return {
            "message": "Expense deleted successfully",
            "expense_id": expense_id
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
