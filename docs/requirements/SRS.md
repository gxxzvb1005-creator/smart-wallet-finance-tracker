# Software Requirements Specification (SRS) — Simplified Baseline
## Smart Wallet & Personal Budget Tracker (`PocketVault`)

## 1. Purpose & Scope
A locally hosted personal wallet tracking web application with two core capabilities:
1. User registration, login, and logout (`FR-AUTH-01`..`04`).
2. Recording, viewing, filtering by wallet (`Cash`, `Bank`, `Card`), and deleting income/expense entries with live per-wallet balance summaries (`FR-ENT-01`..`04`).

## 2. Functional Requirements
- **FR-AUTH-01:** Register with Display Name, unique Email, and Password (`>= 6` chars) stored as a `Werkzeug` hash.
- **FR-AUTH-02:** Authenticate with Email and Password using Flask `session`.
- **FR-AUTH-03:** Sign out and clear session state.
- **FR-AUTH-04:** Protect overview/actions from unauthenticated users and isolate rows by `UserId`.
- **FR-ENT-01:** Record an entry with Title, Wallet (`Cash`, `Bank`, `Card`), Type (`Income`, `Expense`), positive Amount (`DECIMAL(12,2)`), and Date.
- **FR-ENT-02:** View entries newest-first and filter by Wallet.
- **FR-ENT-03:** Delete an entry owned by the signed-in user.
- **FR-ENT-04:** Compute Total Balance and per-wallet balances (`Cash`, `Bank`, `Card`) directly from SQL.

## 3. Non-Functional Requirements
- **NFR-SEC-01:** Parameterized SQL queries (`?`) via `pyodbc`.
- **NFR-UX-01:** Pure HTML5, CSS3 (`#1A1D46`, `#3B3B5E`, `#D5B0B0`, `#F4F0EB`), Vanilla JS, Plus Jakarta Sans, Lucide Icons.
- **NFR-REL-01:** `DECIMAL(12,2)` / `Decimal` arithmetic for all monetary values.
