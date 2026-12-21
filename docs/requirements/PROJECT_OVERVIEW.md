# Project Overview & Scope — Smart Wallet & Personal Budget Tracker

**Project Name:** Smart Wallet & Personal Budget Tracker (`PocketVault`)  
**Repository:** `smart-wallet-finance-tracker`  
**Database:** `SmartWalletFinanceDB` (Microsoft SQL Server Developer Edition)  

---

## 1. Purpose & Domain Model

**PocketVault** helps an individual track personal income, expenses, funding wallets (`Cash`, `Bank`, `Card`), transaction categories, overall monthly spending caps, and periodic financial summaries in a self-hosted local web workspace.

## 2. Core Functional Scope

1. **User Registration & Login** — Account creation, cryptographic password hashing, session authentication, and ownership isolation.
2. **Wallets Management** — Track funding sources (`Cash`, `Bank`, `Card`) with opening balances and live computed net balances.
3. **Category Management** — Create, view, rename, and safely delete unused `Income` and `Expense` categories.
4. **Ledger Entry Management** — Record, filter, edit, and delete income and expense entries linked to a wallet and matching category.
5. **Overall Monthly Budget Caps** — Set a monthly spending limit for a chosen month/year and track real-time consumption (`Within Budget`, `Approaching Cap`, `Over Cap`).
6. **Financial Summaries** — Overview cards for Total Income, Total Expenses, Net Cash Flow, Combined Wallet Balances, and active monthly cap utilization.
7. **Basic Financial Reports** — Category percentage breakdown, wallet flow summary, and 12-month annual cash-flow trend.

## 3. Out of Scope

- Live bank APIs, payment gateways, AI financial advice, multi-currency conversion, cloud hosting, and frontend SPA frameworks.

## 4. Visual Identity

- **Palette:** `#1A1D46` (Deep Midnight Navy), `#3B3B5E` (Slate Indigo), `#D5B0B0` (Dusty Rose), `#F4F0EB` (Warm Alabaster).
- **Layout:** Clean Top-Navigation horizontal workspace with **Plus Jakarta Sans** typography and **Lucide Icons** (Vanilla JS).
