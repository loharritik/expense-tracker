import datetime as dt
from typing import Literal
from fastapi import APIRouter, Depends
from database import get_db, Category
from auth import current_user

router = APIRouter()

SORT = {
    "newest": "date DESC",
    "oldest": "date ASC",
    "price_low": "amount ASC",
    "price_high": "amount DESC",
}

@router.get("/expenses")
def view_expenses(category: Category | None = None,
                  from_date: dt.date | None = None, to_date: dt.date | None = None,
                  sort: Literal["newest", "oldest", "price_low", "price_high"] = "newest",
                  currency: Literal["INR", "USD"] = "INR",
                  user_id: int = Depends(current_user)):
    sql = "SELECT id,name,amount,currency,category,date FROM expenses WHERE user_id=? AND currency=?"
    values = [user_id, currency]
    if category:
        sql += " AND category=?"
        values.append(category)
    if from_date:
        sql += " AND date>=?"
        values.append(from_date.isoformat())
    if to_date:
        sql += " AND date<=?"
        values.append(to_date.isoformat())
    db = get_db()
    rows = db.execute(sql + " ORDER BY " + SORT[sort], values).fetchall()
    db.close()
    total = sum(r["amount"] for r in rows)
    return {"currency": currency, "total": total, "expenses": [dict(r) for r in rows]}
