# Smart Wallet & Personal Budget Tracker (PocketVault — Simplified Edition)

A clean, beginner-friendly Software Engineering Lab web application built with **HTML5, CSS3, Vanilla JavaScript, Python (Flask), and Microsoft SQL Server (`pyodbc`)**.

---

## Main Features

1. **User Authentication:** Register, sign in, and sign out with hashed passwords (`Werkzeug`) and per-user data isolation.
2. **Multi-Wallet Tracking:** Record Income/Expense entries across `Cash`, `Bank`, and `Card` wallets, filter by wallet, delete entries, and view live **Total Balance** plus per-wallet balances.

---

## Technology Stack

- **Frontend:** HTML5, CSS3 (`#1A1D46`, `#3B3B5E`, `#D5B0B0`, `#F4F0EB`), Vanilla JavaScript, Plus Jakarta Sans, Lucide Icons
- **Backend:** Python + Flask (`app/app.py` + `app/db.py`)
- **Database:** Microsoft SQL Server Developer Edition via `pyodbc` + ODBC Driver 18

---

## Repository Structure

```text
smart-wallet-finance-tracker/
├── app/
│   ├── app.py                  # Flask routes and business logic (register, login, overview, add, delete)
│   ├── db.py                   # SQL Server pyodbc connection & init_db()
│   ├── schema.sql              # 2-table SQL Server schema (Users, Entries)
│   ├── templates/              # base.html, auth/login.html, auth/register.html, overview/index.html
│   └── static/                 # css/pocketvault.css, js/pocketvault.js
├── docs/                       # SRS, Architecture, ERD, UML diagrams, Test Plan, Demo Checklist, PDF guide
├── tests/test_app.py           # Automated SQL Server end-to-end test
├── .env.example
├── .gitignore
└── requirements.txt
```

---

## How to Run Locally

1. Copy `.env.example` to `.env` and set your `SECRET_KEY` and local `DB_SERVER` (`localhost`).
2. Install dependencies and run the app:
   ```powershell
   pip install -r requirements.txt
   python -m app.app
   ```
3. Open **`http://127.0.0.1:5000`** in your browser.
4. Run automated tests:
   ```powershell
   python -m pytest -v
   ```
