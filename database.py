import sqlite3
from pathlib import Path
from typing import Literal

Category = Literal["Food", "Travel", "Shopping", "Education", "Entertainment"]

DB_PATH = Path(__file__).resolve().parent / "expenses.db"

def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db

def create_tables():
    db = get_db()
    db.executescript("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        contact TEXT,
        role TEXT NOT NULL DEFAULT 'user');
    CREATE TABLE IF NOT EXISTS expenses(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        amount REAL NOT NULL,
        category TEXT NOT NULL,
        date TEXT NOT NULL,
        currency TEXT NOT NULL DEFAULT 'INR');
    """)
    # add currency to a database made before this column existed
    columns = [c["name"] for c in db.execute("PRAGMA table_info(expenses)")]
    if "currency" not in columns:
        db.execute("ALTER TABLE expenses ADD COLUMN currency TEXT NOT NULL DEFAULT 'INR'")
    db.commit()
    db.close()
