
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from database import create_tables
import users
import expenses
import manage
import reports
import insights


# Create database tables
create_tables()


# Initialize FastAPI application
app = FastAPI(
    title="Personal Expense Tracker",
    description="API for managing users, expenses, reports and analytics",
    version="1.0.0"
)


# Enable CORS for the HTML frontend
# Auth uses Bearer tokens (not cookies), so credentials are not needed.
# Allowing any origin lets the UI work from /app/, Live Server, or file://.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register all API routers
for module in (users, expenses, manage, reports, insights):
    app.include_router(module.router)


# Serve the HTML frontend at /app/
FRONTEND_DIR = Path(__file__).resolve().parent / "frontend"
app.mount("/app", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")


# Root endpoint
@app.get("/")
def home():
    return {
        "message": "Personal Expense Tracker API is running successfully!"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
