Personal Expense Tracker (FastAPI + SQLite)

QUICK START (Windows)
1. Double-click run.bat in this folder.
   It creates or repairs .venv, installs requirements.txt, and starts the API.
2. Open in your browser:
   - App UI:   http://127.0.0.1:8000/app/
   - API docs: http://127.0.0.1:8000/docs
3. Open Register, create an account, then log in with the same
   email and password. The login session is handled automatically;
   no access token has to be pasted anywhere in the app.
4. Keep the run.bat window open while using the app.
   Stop the server with Ctrl+C in that window.

MANUAL START (PowerShell or CMD opened in this folder)
   py -3 -m venv .venv
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   .venv\Scripts\python.exe -m uvicorn main:app --reload

   Or activate the venv first, then run the commands directly:
   .venv\Scripts\activate
   python -m uvicorn main:app --reload

VS CODE
Select the interpreter: Ctrl+Shift+P > Python: Select Interpreter >
.venv\Scripts\python.exe

ADMIN USER
1. Register a user in the app UI (Register page) or via POST /register.
2. Run:  .venv\Scripts\python.exe make_admin.py
3. Enter that user's email, then log out and log in again in the app.
   Admin logins land straight on the Admin Dashboard; the API URL, admin
   token and dashboard data are handled automatically. The Admin Dashboard
   link only appears in the sidebar for admin accounts.

NOTES
- Requires Python 3.10 or newer (built and tested here with Python 3.14).
- expenses.db lives next to database.py and is created automatically.
- The frontend is also still compatible with VS Code Live Server on port 5500,
  but the backend must be running (run.bat) for any page to work.
  Opening frontend/index.html directly (file://) only works while run.bat runs.
  If you see "Cannot reach the backend at http://127.0.0.1:8000", the server is
  not running: double-click run.bat, keep the window open, refresh the page.
