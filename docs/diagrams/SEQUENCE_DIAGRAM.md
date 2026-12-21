# Sequence Diagrams
## Smart Wallet & Personal Budget Tracker (`PocketVault`)

## 1. Record Ledger Entry (`POST /ledger/new`)

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Web as ledger_web.py
    participant Logic as LedgerService
    participant WalletDAO as WalletDAO
    participant CatDAO as CategoryDAO
    participant LedgerDAO as LedgerDAO
    participant DB as SQL Server (pyodbc)

    User->>Web: POST /ledger/new (polarity, wallet_id, category_id, amount, date, note)
    Web->>Logic: create_entry(user_id, form_data)
    Logic->>WalletDAO: get_by_id_and_user(wallet_id, user_id)
    WalletDAO->>DB: SELECT * FROM Wallets WHERE WalletId = ? AND UserId = ?
    DB-->>WalletDAO: Wallet or None
    Logic->>CatDAO: get_by_id_and_user(category_id, user_id)
    CatDAO->>DB: SELECT * FROM Categories WHERE CategoryId = ? AND UserId = ?
    DB-->>CatDAO: Category or None

    alt Missing wallet OR category polarity mismatch
        Logic-->>Web: Raise ValidationError
        Web-->>User: Re-render form with error message
    else Valid wallet and matching polarity
        Logic->>LedgerDAO: create(user_id, wallet_id, category_id, polarity, amount, date, note)
        LedgerDAO->>DB: INSERT INTO LedgerEntries (...) VALUES (?, ?, ?, ?, ?, ?, ?)
        DB-->>LedgerDAO: Commit OK
        LedgerDAO-->>Logic: LedgerEntry
        Logic-->>Web: Entry saved
        Web-->>User: 302 Redirect to /ledger/
    end
```

## 2. Overview & Monthly Cap Evaluation (`GET /`)

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Web as overview_web.py
    participant Analytics as AnalyticsService
    participant WalletDAO as WalletDAO
    participant LedgerDAO as LedgerDAO
    participant CapService as CapService
    participant DB as SQL Server (pyodbc)

    User->>Web: GET /?year=2026&month=12
    Web->>Analytics: get_overview(user_id, 2026, 12)
    Analytics->>WalletDAO: list_with_balances(user_id)
    WalletDAO->>DB: SELECT Wallets + SUM(Income) - SUM(Expense)
    DB-->>WalletDAO: WalletBalance rows
    Analytics->>LedgerDAO: get_period_totals(user_id, start_date, end_date)
    LedgerDAO->>DB: SELECT Polarity, SUM(Amount) FROM LedgerEntries ...
    DB-->>LedgerDAO: Period totals
    Analytics->>CapService: get_cap_progress(user_id, 2026, 12, total_expense)
    CapService->>DB: SELECT CapAmount FROM MonthlyCaps WHERE UserId=? AND CapYear=? AND CapMonth=?
    DB-->>CapService: CapAmount or None
    Analytics-->>Web: Overview summary dict
    Web-->>User: 200 OK (overview/index.html)
```
