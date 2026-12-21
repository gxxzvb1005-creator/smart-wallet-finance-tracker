# Software Architecture & Design Description
## Smart Wallet & Personal Budget Tracker (`PocketVault`)

| Metadata | Details |
| :--- | :--- |
| **Document Version** | `1.0` |
| **Aligned SRS Baseline** | `docs/requirements/SRS.md` v1.0 |

---

## 1. Architecture Overview

**PocketVault** implements a 4-layer monolithic Flask architecture with server-rendered Jinja2 HTML5 templates and progressive Vanilla JavaScript enhancements:

```mermaid
flowchart TB
    Browser["Presentation Layer\nTop-Navbar HTML5 + CSS3 (#1A1D46 Palette) + Vanilla JS + Lucide"]
    Web["Web Layer (app/web/)\nBlueprints: auth, overview, wallets, categories, ledger, caps, reports"]
    Logic["Logic Layer (app/logic/)\nServices, Decimal/Date Validators, Domain Exceptions"]
    Data["Data Layer (app/data/ & app/database.py)\nParameterized pyodbc DAOs + Request-Scoped Connection"]
    DB["Microsoft SQL Server Developer Edition\n(SmartWalletFinanceDB)"]

    Browser <-->|"HTTP (localhost:5000)"| Web
    Web --> Logic
    Logic --> Data
    Data <-->|"pyodbc (ODBC Driver 18)"| DB
```

---

## 2. Package Structure & Responsibilities

- **`app/__init__.py`:** Flask application factory, CSRF enforcement hook, `| money` Jinja filter, global template context, error handlers (`400`, `404`, `500`).
- **`app/config.py`:** Loads `.env` and constructs the ODBC Driver 18 connection string.
- **`app/database.py`:** Manages request-scoped `pyodbc.Connection` via `flask.g`, teardown closure, and `flask init-db`.
- **`app/domain/`:** Typed `@dataclass` entities (`User`, `Wallet`, `Category`, `LedgerEntry`, `WalletBalance`, `MonthlyCapProgress`).
- **`app/data/`:** DAOs (`UserDAO`, `WalletDAO`, `CategoryDAO`, `LedgerDAO`, `CapDAO`) executing parameterized T-SQL (`?`) strictly filtered by `UserId`.
- **`app/logic/`:** Services (`AuthService`, `WalletService`, `CategoryService`, `LedgerService`, `CapService`, `AnalyticsService`) enforcing `BR-01`..`BR-05` and `Decimal` calculations.
- **`app/web/`:** Flask Blueprints handling routing, `@login_required`, flash feedback, and Post/Redirect/Get redirects.

---

## 3. Data Flow (Record Ledger Entry)

1. User submits `POST /ledger/create` with `polarity`, `wallet_id`, `category_id`, `amount`, `entry_date`, `note`.
2. `ledger_web.py` verifies `@login_required` and delegates to `LedgerService.create_entry(...)`.
3. `LedgerService` validates positive 2-decimal `Decimal` amount, date, note length, checks `WalletDAO.get_by_id_and_user()`, checks `CategoryDAO.get_by_id_and_user()`, and verifies `category.polarity == entry.polarity` (`BR-03`).
4. `LedgerDAO.create(...)` executes parameterized `INSERT INTO dbo.LedgerEntries` and commits.
5. Wallet balances (`BR-04`), monthly cap progress (`BR-01`), and reports update dynamically on next render from committed SQL Server data.
