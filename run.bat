@echo off
setlocal
cd /d "%~dp0"

set "PY=.venv\Scripts\python.exe"
set "APP_URL=http://127.0.0.1:8000/app/"

rem Recreate the venv if it is missing or broken (for example, copied from another PC)
"%PY%" -c "import sys" >nul 2>&1
if errorlevel 1 (
    echo Creating virtual environment...
    if exist .venv rmdir /s /q .venv
    py -3 -m venv .venv 2>nul
    if errorlevel 1 python -m venv .venv
    if errorlevel 1 (
        echo Failed to create .venv. Install Python 3 from https://www.python.org/downloads/
        pause
        exit /b 1
    )
)

rem Install dependencies only if they are missing
"%PY%" -c "import fastapi, uvicorn, jwt, bcrypt, email_validator" >nul 2>&1
if errorlevel 1 (
    "%PY%" -m pip install -r requirements.txt
    if errorlevel 1 (
        pause
        exit /b 1
    )
)

echo Starting Expense Tracker at %APP_URL%
echo Keep this window open while you use the app. Press Ctrl+C to stop.

rem Open the browser only after the server actually answers /health
start "" /b "%PY%" open_app.py

"%PY%" -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
echo.
echo Server stopped. If this was unexpected, read the error above.
pause
