
import datetime as dt
from enum import Enum
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from database import get_db
from auth import current_user


router = APIRouter()


# ==========================================
# CATEGORY OPTIONS FOR ADMIN DASHBOARD
# ==========================================

class ExpenseCategory(str, Enum):
    Food = "Food"
    Education = "Education"
    Travel = "Travel"
    Entertainment = "Entertainment"
    Shopping = "Shopping"


# ==========================================
# 1. EXPENSE ANALYTICS
# ==========================================

class View(str, Enum):
    high_to_low = "Highest to lowest"
    low_to_high = "Lowest to highest"
    most = "Most spend in month"
    least = "Least spend in month"


@router.get("/expenses/analytics")
def analytics(
    month: Optional[str] = Query(
        default=None,
        pattern=r"^\d{4}-(0[1-9]|1[0-2])$"
    ),
    view: View = Query(default=View.high_to_low),
    currency: str = Query(default="INR"),
    user_id: int = Depends(current_user)
):
    if currency not in ("INR", "USD"):
        raise HTTPException(
            status_code=422,
            detail="Currency must be INR or USD"
        )

    month = month or dt.date.today().strftime("%Y-%m")

    db = get_db()

    try:
        rows = db.execute(
            """
            SELECT
                category,
                SUM(amount) AS amount
            FROM expenses
            WHERE user_id = ?
              AND substr(date, 1, 7) = ?
              AND currency = ?
            GROUP BY category
            ORDER BY amount DESC
            """,
            (user_id, month, currency)
        ).fetchall()

        total = sum(row["amount"] for row in rows)

        highest = rows[0]["category"] if rows else None

        if view == View.low_to_high:
            rows = rows[::-1]

        elif view == View.most and rows:
            highest_amount = rows[0]["amount"]
            rows = [
                row for row in rows
                if row["amount"] == highest_amount
            ]

        elif view == View.least and rows:
            lowest_amount = rows[-1]["amount"]
            rows = [
                row for row in rows
                if row["amount"] == lowest_amount
            ]

        return {
            "month": month,
            "currency": currency,
            "total": total,
            "highest_category": highest,
            "categories": [
                {
                    "category": row["category"],
                    "amount": row["amount"],
                    "percentage": round(
                        row["amount"] * 100 / total, 2
                    ) if total else 0
                }
                for row in rows
            ]
        }

    finally:
        db.close()


# ==========================================
# 2. ADMIN DASHBOARD WITH CATEGORY FILTER
# ==========================================

@router.get("/admin/dashboard")
def dashboard(
    category: Optional[ExpenseCategory] = Query(
        default=None,
        description="Select a category to filter users and expenses"
    ),
    user_id: int = Depends(current_user)
):

    db = get_db()

    try:

        # ----------------------------------
        # VERIFY ADMIN ACCESS
        # ----------------------------------

        admin = db.execute(
            """
            SELECT role
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

        if not admin or str(admin["role"]).lower() != "admin":
            raise HTTPException(
                status_code=403,
                detail="Admins only"
            )

        # Convert Enum to string for SQLite
        selected_category = (
            category.value if category is not None else None
        )

        # ----------------------------------
        # GET USERS
        # ----------------------------------

        if selected_category is not None:

            user_rows = db.execute(
                """
                SELECT DISTINCT
                    u.id,
                    u.name,
                    u.email,
                    u.role
                FROM users u
                INNER JOIN expenses e
                    ON u.id = e.user_id
                WHERE e.category = ?
                ORDER BY u.id
                """,
                (selected_category,)
            ).fetchall()

        else:

            user_rows = db.execute(
                """
                SELECT
                    id,
                    name,
                    email,
                    role
                FROM users
                ORDER BY id
                """
            ).fetchall()

        # ----------------------------------
        # GET EXPENSES
        # ----------------------------------

        if selected_category is not None:

            expense_rows = db.execute(
                """
                SELECT
                    id,
                    user_id,
                    name,
                    amount,
                    category,
                    date,
                    currency
                FROM expenses
                WHERE category = ?
                ORDER BY date DESC, id DESC
                """,
                (selected_category,)
            ).fetchall()

        else:

            expense_rows = db.execute(
                """
                SELECT
                    id,
                    user_id,
                    name,
                    amount,
                    category,
                    date,
                    currency
                FROM expenses
                ORDER BY date DESC, id DESC
                """
            ).fetchall()

        # ----------------------------------
        # INITIALIZE USER DETAILS
        # ----------------------------------

        user_details = {}

        for user in user_rows:

            user_details[user["id"]] = {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"],
                "role": user["role"],
                "total_expense_count": 0,
                "total_by_currency": {},
                "category_breakdown": {},
                "expenses": []
            }

        # ----------------------------------
        # ORGANIZE EXPENSES USER-WISE
        # ----------------------------------

        for expense in expense_rows:

            uid = expense["user_id"]

            if uid not in user_details:
                continue

            user = user_details[uid]

            expense_category = expense["category"]
            currency = expense["currency"]
            amount = float(expense["amount"])

            # Count expenses
            user["total_expense_count"] += 1

            # Total amount by currency
            user["total_by_currency"][currency] = (
                user["total_by_currency"].get(currency, 0)
                + amount
            )

            # Category breakdown
            if expense_category not in user["category_breakdown"]:
                user["category_breakdown"][expense_category] = {}

            user["category_breakdown"][expense_category][currency] = (
                user["category_breakdown"][expense_category].get(
                    currency, 0
                ) + amount
            )

            # Individual expense details
            user["expenses"].append({
                "expense_id": expense["id"],
                "name": expense["name"],
                "amount": amount,
                "currency": currency,
                "category": expense_category,
                "date": expense["date"]
            })

        # ----------------------------------
        # ADMIN DASHBOARD RESPONSE
        # ----------------------------------

        return {
            "message": "Admin dashboard retrieved successfully",
            "selected_category": selected_category,
            "total_users": len(user_details),
            "total_expenses": len(expense_rows),
            "users": list(user_details.values())
        }

    finally:
        db.close()
