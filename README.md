# Smart Wallet & Personal Budget Tracker (PocketVault)

> **Project Status:** Working Prototype Complete & Verified

An academic Software Engineering Lab project demonstrating full lifecycle engineering—requirements specification, UML & ERD modeling, layered Flask architecture, Microsoft SQL Server persistence via `pyodbc`, automated testing, and a clean top-navigation fintech interface.

---

## Table of Contents

1. [Problem Statement](#problem-statement)
2. [Project Objectives](#project-objectives)
3. [Main Features](#main-features)
4. [Technology Stack](#technology-stack)
5. [Architecture Overview](#architecture-overview)
6. [Repository Structure](#repository-structure)
7. [Setup & Installation Instructions](#setup--installation-instructions)
8. [Environment Variables Configuration](#environment-variables-configuration)
9. [SQL Server Database Setup](#sql-server-database-setup)
10. [Running the Application Locally](#running-the-application-locally)
11. [Testing Instructions](#testing-instructions)
12. [Screenshots](#screenshots)
13. [Team Members](#team-members)
14. [Academic Project Context](#academic-project-context)

---

## Problem Statement

Individuals who manage money across multiple sources (such as cash on hand, bank accounts, and debit cards) often lose track of both their per-wallet balances and their overall monthly spending limit. Relying on scattered notes or complex spreadsheets makes it difficult to verify cash flow, categorize expenses accurately, and spot overspending early.

**PocketVault (Smart Wallet & Personal Budget Tracker)** solves this locally through a structured web application backed by Microsoft SQL Server, connecting every recorded income and expense entry to a personal wallet, category, and overall monthly budget cap.

---

## Project Objectives

- Follow disciplined Software Engineering phases from requirements elicitation through design, implementation, and verification.
- Deliver traceable academic artifacts (`SRS.md`, 5 UML diagrams, `ERD.md`, `ARCHITECTURE.md`, `DATABASE_DESIGN.md`, `TEST_PLAN.md`, and `DEMO_CHECKLIST.md`).
- Build a clean layered Flask backend separating HTTP routes, business logic, data access objects (`pyodbc`), and domain entities.
- Enforce security fundamentals: salted password hashing, parameterized SQL queries, CSRF protection, server-side validation, and environment-based configuration.
- Deliver a responsive top-navigation fintech UI built exclusively with HTML5, CSS3, Vanilla JavaScript, Plus Jakarta Sans, and Lucide Icons.

---

## Main Features

- **User Registration & Authentication:** Account sign-up, hashed passwords (`Werkzeug`), session authentication, CSRF protection, and strict per-user data isolation.
- **Personal Wallets Management:** Create and manage funding wallets (`Cash`, `Bank`, `Card`) with opening balances and live calculated balances.
- **Transaction Categories:** Create, rename, and delete unused `Income` and `Expense` categories with referential integrity protection.
- **Ledger Entries (Income & Expenses):** Record, view, filter (by date range, polarity, wallet, or category), edit, and delete financial entries with atomic wallet balance updates.
- **Overall Monthly Budget Caps:** Configure an overall monthly spending limit per month/year and track real-time utilization (`Within Budget`, `Approaching Cap`, `Over Cap`).
- **Financial Summaries:** Monthly overview cards (Total Income, Total Expenses, Net Cash Flow, Combined Wallet Balance) and monthly budget progress.
- **Basic Financial Reports:** Category share breakdown, wallet activity summary, and 12-month annual cash-flow comparison.

---

## Technology Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript (no frontend frameworks) |
| **Typography & Icons** | Plus Jakarta Sans (Google Fonts), Lucide Icons (Vanilla JS) |
| **Backend** | Python, Flask |
| **Database** | Microsoft SQL Server (Developer Edition) |
| **DB Connectivity** | `pyodbc` with Microsoft ODBC Driver 18 for SQL Server |
| **Testing** | `pytest` (unit + SQL Server integration tests) |
| **Version Control** | Git, GitHub |
| **Deployment** | Localhost only (`http://127.0.0.1:5000`) |

---

## Architecture Overview

The application uses a layered server-rendered Flask architecture (`docs/design/ARCHITECTURE.md`):

- **`app/web/` (Blueprints):** Request handling, `@login_required` guard, input extraction, Post/Redirect/Get responses.
- **`app/logic/` (Services):** Business rules, input validation, `Decimal` math, budget cap classification, and report aggregation.
- **`app/data/` (DAOs):** Parameterized `pyodbc` T-SQL queries scoped strictly by `UserId`.
- **`app/domain/` (Entities):** Typed Python dataclasses (`User`, `Wallet`, `Category`, `LedgerEntry`, `MonthlyCapSummary`).
- **`app/templates/` & `app/static/`:** Top-navigation Jinja2 HTML5 views styled with CSS3 brand tokens (`#1A1D46`, `#3B3B5E`, `#D5B0B0`, `#F4F0EB`) and Vanilla JS helpers.

---

## Repository Structure

```text
smart-wallet-finance-tracker/
├── app/
│   ├── __init__.py             # Flask app factory, CSRF protection, filters, error handlers
│   ├── config.py               # Environment config & ODBC Driver 18 connection builder
│   ├── database.py             # Request-scoped pyodbc connection & flask init-db command
│   ├── schema.sql              # Idempotent SQL Server DDL (5 tables, constraints, indexes)
│   ├── domain/                 # Domain dataclasses
│   ├── data/                   # Parameterized pyodbc Data Access Objects (DAOs)
│   ├── logic/                  # Services, validators, and domain exceptions
│   ├── web/                    # Flask route Blueprints
│   ├── templates/              # Top-navbar HTML5 Jinja2 templates
│   └── static/                 # Brand CSS3 tokens and Vanilla JavaScript
├── docs/
│   ├── requirements/           # PROJECT_OVERVIEW.md, SRS.md
│   ├── design/                 # ARCHITECTURE.md, DATABASE_DESIGN.md
│   ├── diagrams/               # ERD.md & 5 UML diagrams
│   ├── testing/                # TEST_PLAN.md, DEMO_CHECKLIST.md
│   └── PROJECT_GUIDE_AR.pdf    # Detailed Egyptian Arabic project walkthrough PDF
├── tests/
│   ├── test_logic_unit.py
│   └── test_sqlserver_e2e.py
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
└── run.py
```

---

## Setup & Installation Instructions

1. Install **Python 3.10+**, **Microsoft SQL Server Developer Edition**, and **Microsoft ODBC Driver 18 for SQL Server**.
2. Clone the repository and install Python dependencies:

   ```powershell
   git clone https://github.com/gxxzvb1005-creator/smart-wallet-finance-tracker.git
   cd smart-wallet-finance-tracker
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

---

## Environment Variables Configuration

Copy `.env.example` to `.env` and configure your `SECRET_KEY` and local SQL Server instance:

```powershell
Copy-Item .env.example .env
```

Never commit `.env` or any real credentials to Git.

---

## SQL Server Database Setup

Ensure local SQL Server (`MSSQLSERVER`) is running, then run the idempotent initialization command:

```powershell
python -m flask --app run.py init-db
```

This creates `SmartWalletFinanceDB` (if missing) and applies `app/schema.sql` (`dbo.Users`, `dbo.Wallets`, `dbo.Categories`, `dbo.LedgerEntries`, `dbo.MonthlyCaps`).

---

## Running the Application Locally

```powershell
python run.py
```

Open **`http://127.0.0.1:5000`** in your browser.

---

## Testing Instructions

```powershell
python -m pytest -v
```

See [`docs/testing/TEST_PLAN.md`](docs/testing/TEST_PLAN.md) for the complete test suite results and defect log.

---

## Screenshots

*Add browser screenshots captured from your local run:*

| View | Preview |
| :--- | :--- |
| Sign In & Registration | *Capture from `http://127.0.0.1:5000/login`* |
| Overview & Wallet Balances | *Capture from `http://127.0.0.1:5000/`* |
| Ledger Entries & Filters | *Capture from `http://127.0.0.1:5000/ledger/`* |
| Monthly Caps & Reports | *Capture from `http://127.0.0.1:5000/caps/` & `/reports/`* |

---

## Team Members

| Name | Role | Student ID | GitHub |
| :--- | :--- | :--- | :--- |
| `[Team Member 1]` | `[Role / Responsibilities]` | `[Student ID]` | `[GitHub Handle]` |
| `[Team Member 2]` | `[Role / Responsibilities]` | `[Student ID]` | `[GitHub Handle]` |

*(Replace placeholders with actual team member details.)*

---

## Academic Project Context

- **Course:** Software Engineering Lab (3rd Year Computer Science)
- **Repository:** `https://github.com/gxxzvb1005-creator/smart-wallet-finance-tracker`
- **Mandatory Deliverables Covered:** Requirements & Stakeholders, SRS, 5 UML Diagrams + ERD, Architecture & Database Design, Test Plan with Executed Results & Defect Log, Working Prototype, and Demo Checklist.
