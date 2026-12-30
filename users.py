
import sqlite3
import bcrypt

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr, Field

from database import get_db
from auth import create_token, current_user


router = APIRouter()


# ==========================================
# REQUEST MODELS
# ==========================================

class Register(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=64)
    contact: str | None = None


class Login(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


# ==========================================
# REGISTER NEW USER
# ==========================================

@router.post("/register")
def register(u: Register):

    # bcrypt supports a maximum of 72 password bytes
    if len(u.password.encode("utf-8")) > 72:
        raise HTTPException(
            status_code=400,
            detail="Password must not exceed 72 bytes."
        )

    hashed = bcrypt.hashpw(
        u.password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    db = get_db()

    try:
        db.execute(
            """
            INSERT INTO users
            (name, email, password, contact, role)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                u.name,
                str(u.email).lower(),
                hashed,
                u.contact,
                "user"
            )
        )

        db.commit()

        return {
            "message": "Registration successful. Please login."
        }

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=400,
            detail="Email already registered."
        )

    finally:
        db.close()


# ==========================================
# LOGIN USER OR ADMIN
# ==========================================

@router.post("/login")
def login(u: Login):

    if len(u.password.encode("utf-8")) > 72:
        raise HTTPException(
            status_code=401,
            detail="Wrong email or password."
        )

    db = get_db()

    try:
        row = db.execute(
            """
            SELECT id, name, email, password, contact, role
            FROM users
            WHERE email = ?
            """,
            (str(u.email).lower(),)
        ).fetchone()

        if not row:
            raise HTTPException(
                status_code=401,
                detail="Wrong email or password."
            )

        if not bcrypt.checkpw(
            u.password.encode("utf-8"),
            row["password"].encode("utf-8")
        ):
            raise HTTPException(
                status_code=401,
                detail="Wrong email or password."
            )

        token = create_token(row["id"])

        return {
            "message": "Login successful",
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": row["id"],
                "name": row["name"],
                "email": row["email"],
                "contact": row["contact"],
                "role": row["role"]
            }
        }

    finally:
        db.close()


# ==========================================
# GET LOGGED-IN USER PROFILE
# ==========================================

@router.get("/users/me")
def get_my_profile(
    user_id: int = Depends(current_user)
):

    db = get_db()

    try:
        row = db.execute(
            """
            SELECT id, name, email, contact, role
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

        if not row:
            raise HTTPException(
                status_code=404,
                detail="User not found."
            )

        return {
            "message": "Profile retrieved successfully",
            "user": dict(row)
        }

    finally:
        db.close()
