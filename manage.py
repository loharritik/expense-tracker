import datetime as dt
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from database import get_db, Category
from auth import current_user

router = APIRouter()

class ExpenseUpdate(BaseModel):
    name: str | None = Field(None, min_length=1)
    amount: float | None = Field(None, gt=0)
    category: Category | None = None
    date: dt.date | None = None

@router.put("/expenses/{expense_id}")
def update_expense(expense_id: int, e: ExpenseUpdate, user_id: int = Depends(current_user)):
    fields = e.model_dump(exclude_none=True, mode="json")
    if not fields:
        raise HTTPException(400, "Nothing to update")
    changes = ", ".join(f"{key}=?" for key in fields)
    db = get_db()
    cur = db.execute(f"UPDATE expenses SET {changes} WHERE id=? AND user_id=?",
                     [*fields.values(), expense_id, user_id])
    db.commit()
    db.close()
    if cur.rowcount == 0:
        raise HTTPException(404, "Expense not found")
    return {"message": "Expense updated"}
