# Entity Relationship Diagram (ERD)
## Smart Wallet & Personal Budget Tracker (`SmartWalletFinanceDB`)

```mermaid
erDiagram
    USERS ||--o{ WALLETS : owns
    USERS ||--o{ CATEGORIES : defines
    USERS ||--o{ LEDGER_ENTRIES : records
    USERS ||--o{ MONTHLY_CAPS : configures
    WALLETS ||--o{ LEDGER_ENTRIES : funds
    CATEGORIES ||--o{ LEDGER_ENTRIES : classifies

    USERS {
        INT UserId PK
        NVARCHAR(100) DisplayName
        NVARCHAR(255) Email UK
        NVARCHAR(255) PasswordHash
        DATETIME2 CreatedAt
    }

    WALLETS {
        INT WalletId PK
        INT UserId FK
        NVARCHAR(50) WalletName
        VARCHAR(20) WalletType "Cash | Bank | Card"
        DECIMAL(12_2) OpeningBalance ">= 0"
        DATETIME2 CreatedAt
    }

    CATEGORIES {
        INT CategoryId PK
        INT UserId FK
        NVARCHAR(50) CategoryName
        VARCHAR(10) Polarity "Income | Expense"
        DATETIME2 CreatedAt
    }

    LEDGER_ENTRIES {
        INT EntryId PK
        INT UserId FK
        INT WalletId FK
        INT CategoryId FK
        VARCHAR(10) Polarity "Income | Expense"
        DECIMAL(12_2) Amount "> 0"
        DATE EntryDate
        NVARCHAR(250) Note "NULLABLE"
        DATETIME2 CreatedAt
        DATETIME2 UpdatedAt
    }

    MONTHLY_CAPS {
        INT CapId PK
        INT UserId FK
        SMALLINT CapYear
        TINYINT CapMonth "1..12"
        DECIMAL(12_2) CapAmount "> 0"
        DATETIME2 CreatedAt
        DATETIME2 UpdatedAt
    }
```

## Relationships & Cardinalities

| Relationship | Cardinality | Foreign Key | Delete Rule | Justification |
| :--- | :---: | :--- | :--- | :--- |
| `Users` → `Wallets` | `1 : N` | `Wallets.UserId` | `NO ACTION` | Each user owns multiple funding wallets (`Cash`, `Bank`, `Card`). |
| `Users` → `Categories` | `1 : N` | `Categories.UserId` | `NO ACTION` | Each user defines personal income and expense categories. |
| `Users` → `LedgerEntries` | `1 : N` | `LedgerEntries.UserId` | `NO ACTION` | Each user owns their ledger entries (`FR-AUTH-05`). |
| `Users` → `MonthlyCaps` | `1 : N` | `MonthlyCaps.UserId` | `NO ACTION` | Each user configures at most one overall spending cap per `(Year, Month)`. |
| `Wallets` → `LedgerEntries` | `1 : N` | `LedgerEntries.WalletId` | `NO ACTION` | Each ledger entry debits or credits one wallet (`BR-02`, `BR-04`). |
| `Categories` → `LedgerEntries` | `1 : N` | `LedgerEntries.CategoryId` | `NO ACTION` | Each ledger entry is classified by one matching-polarity category (`BR-02`, `BR-03`). |
