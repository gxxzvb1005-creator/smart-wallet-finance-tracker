# Software Requirements Specification (SRS)
## Smart Wallet & Personal Budget Tracker (`PocketVault`)

| Metadata | Details |
| :--- | :--- |
| **Document Version** | `1.0 (Approved Baseline)` |
| **Repository** | `smart-wallet-finance-tracker` |
| **Target Environment** | Localhost (Python/Flask + Microsoft SQL Server Developer Edition) |

---

## 1. Introduction

### 1.1 Purpose
This SRS defines the stakeholders, functional requirements, non-functional requirements, domain rules, constraints, and acceptance criteria for **Smart Wallet & Personal Budget Tracker (`PocketVault`)**.

### 1.2 Scope
The application enables an individual user to register, sign in, manage personal wallets and transaction categories, record and maintain income/expense ledger entries, configure overall monthly spending caps, and inspect summaries and basic reports locally.

**Out of Scope:** Bank integrations, payment gateways, AI advisors, multi-currency exchange, cloud services, and frontend SPA frameworks.

---

## 2. Stakeholders & Domain Rules

### 2.1 Stakeholders

| Stakeholder ID | Stakeholder | Role / Interest | Key Needs |
| :--- | :--- | :--- | :--- |
| **STK-01** | **Individual End User** | Primary user tracking personal cash, bank/card balances, and monthly spending | Simple ledger entry, accurate wallet balances, clear monthly cap alerts, private data |
| **STK-02** | **Student Software Engineer** | Designs, implements, and tests the system | Clean layered architecture, parameterized SQL, strict separation of logic and UI |
| **STK-03** | **Course Instructor / Evaluator** | Reviews SE artifacts and live demo | Consistent SRS, UML, ERD, executed tests, and defensible architectural choices |

### 2.2 Domain Business Rules

| Rule ID | Rule | Rationale |
| :--- | :--- | :--- |
| **BR-01** | **Overall Monthly Spending Cap:** Monthly budgets operate as a single overall expense cap per `(User, Year, Month)`. | Keeps monthly spending control intuitive while tracking wallet-level balances separately. |
| **BR-02** | **Referential Integrity on Delete:** Wallets and Categories referenced by any ledger entry cannot be deleted. | Prevents accidental loss of historical ledger records via cascade deletion. |
| **BR-03** | **Polarity Consistency:** A ledger entry's polarity (`Income` or `Expense`) must match the chosen category's polarity. | Prevents invalid semantic combinations (e.g., logging an expense under `Salary`). |
| **BR-04** | **Live Wallet Balance Derivation:** Wallet balance is computed dynamically as `OpeningBalance + TotalIncome - TotalExpense`. | Eliminates stale cached balance drift when entries are edited or deleted. |
| **BR-05** | **Single Display Currency:** Amounts use `DECIMAL(12, 2)` and display with a single configured currency label (`EGP` default, no conversion). | Guarantees exact monetary precision without multi-currency complexity. |

---

## 3. Functional Requirements

### 3.1 Authentication (`FR-AUTH`)
- **FR-AUTH-01:** Allow registration with display name (2–100 chars), unique email, and password (`>= 8` chars) with confirmation.
- **FR-AUTH-02:** Store salted cryptographic password hashes (`Werkzeug`) only.
- **FR-AUTH-03:** Authenticate registered users via email/password and establish an isolated server session.
- **FR-AUTH-04:** Provide logout clearing the active session.
- **FR-AUTH-05:** Restrict all financial routes to authenticated users and isolate all queries by `UserId`.

### 3.2 Wallets (`FR-WAL`)
- **FR-WAL-01:** Create a wallet with name (2–50 chars, unique per user case-insensitively), wallet type (`Cash`, `Bank`, `Card`), and non-negative opening balance (`>= 0.00`).
- **FR-WAL-02:** List all user wallets with computed live balance, total inflows, total outflows, and usage flag.
- **FR-WAL-03:** Rename a wallet or adjust its opening balance.
- **FR-WAL-04:** Delete an unused wallet; block deletion if ledger entries reference it (`BR-02`).

### 3.3 Categories (`FR-CAT`)
- **FR-CAT-01:** Create a category with name (2–50 chars) and polarity (`Income` or `Expense`).
- **FR-CAT-02:** Prevent duplicate category names per `(User, Polarity)` case-insensitively.
- **FR-CAT-03:** View categories separated by `Income` and `Expense` with in-use indicators.
- **FR-CAT-04:** Rename an existing category.
- **FR-CAT-05:** Delete an unused category; block deletion if referenced by ledger entries (`BR-02`).

### 3.4 Ledger Entries (`FR-LED`)
- **FR-LED-01:** Record an entry with polarity (`Income`/`Expense`), wallet, matching category (`BR-03`), amount (`> 0.00`), entry date, and optional note (`<= 250` chars).
- **FR-LED-02:** View ledger entries sorted newest-first.
- **FR-LED-03:** Filter ledger entries by date range, polarity, wallet, and category.
- **FR-LED-04:** Edit an existing ledger entry with full validation.
- **FR-LED-05:** Delete a ledger entry after confirmation.

### 3.5 Overall Monthly Spending Caps (`FR-CAP`)
- **FR-CAP-01:** Set or update an overall monthly spending cap (`> 0.00`) for a target `(Year, Month)` (`BR-01`).
- **FR-CAP-02:** Compute total monthly expense, remaining allowance, utilization %, and status: `Within Budget` (`< 80%`), `Approaching Cap` (`80%–100%`), `Over Cap` (`> 100%`).
- **FR-CAP-03:** Delete a monthly cap without affecting ledger entries.

### 3.6 Summaries & Reports (`FR-REP`)
- **FR-REP-01:** Dashboard overview for selected month/year showing Total Income, Total Expenses, Net Cash Flow, Combined Wallet Balance, Monthly Cap progress, and recent entries.
- **FR-REP-02:** Category breakdown report (Income & Expense percentage shares) and Wallet flow summary for a selected month/year.
- **FR-REP-03:** 12-month annual cash-flow trend table for a selected year.

---

## 4. Non-Functional Requirements

- **NFR-SEC-01:** All SQL queries shall use parameterized `pyodbc` statements (`?` placeholders).
- **NFR-SEC-02:** All `POST` forms shall validate a per-session CSRF token; login shall clear prior session state to prevent session fixation.
- **NFR-SEC-03:** Passwords shall be hashed; database credentials and `SECRET_KEY` shall reside in `.env` only.
- **NFR-UX-01:** Pure HTML5, CSS3, and Vanilla JavaScript (no React/Vue/Angular).
- **NFR-UX-02:** Consistent brand palette (`#1A1D46`, `#3B3B5E`, `#D5B0B0`, `#F4F0EB`), **Plus Jakarta Sans** font, and **Lucide Icons**, responsive across desktop, tablet, and mobile.
- **NFR-REL-01:** Monetary fields shall use `DECIMAL(12, 2)` in SQL Server and `decimal.Decimal` in Python.
- **NFR-ENV-01:** Runs locally on `http://127.0.0.1:5000` with SQL Server Developer Edition, `pyodbc`, and ODBC Driver 18.

---

## 5. Acceptance Criteria

- **AC-01:** Registration, login, logout, password hashing, CSRF rejection, and cross-user isolation verified.
- **AC-02:** Wallets compute accurate live balances and block deletion when referenced.
- **AC-03:** Categories prevent duplicates and block deletion when referenced.
- **AC-04:** Ledger entries validate polarity/category alignment, decimal precision, filters, edits, and deletions.
- **AC-05:** Monthly spending caps classify `Within Budget`, `Approaching Cap`, and `Over Cap` accurately and reflect live entries in summaries and reports.
