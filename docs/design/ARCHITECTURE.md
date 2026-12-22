# Software Architecture (Simplified)
## Smart Wallet & Personal Budget Tracker (`PocketVault`)

```mermaid
flowchart LR
    Browser["Browser (Top-Navbar HTML5 + CSS3 + Vanilla JS)"] <-->|"HTTP (localhost:5000)"| Flask["app/app.py (Flask Routes + Validation)"]
    Flask -->|"get_connection()"| DB["app/db.py (pyodbc)"]
    DB <-->|"ODBC Driver 18"| SQL["SQL Server (SmartWalletFinanceDB)"]
```

- **`app/app.py`:** Flask routes (`/register`, `/login`, `/logout`, `/`, `/add`, `/delete/<id>`), input validation, and Jinja2 template rendering.
- **`app/db.py`:** ODBC Driver 18 connection string builder, `get_connection()`, and `init_db()`.
- **`app/schema.sql`:** Defines `dbo.Users` and `dbo.Entries`.
- **`app/templates/` & `app/static/`:** Top-Navbar HTML5 templates styled with `pocketvault.css` and Lucide icons in `pocketvault.js`.
