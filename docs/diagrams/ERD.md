# Entity Relationship Diagram (ERD)
## Smart Wallet & Personal Budget Tracker (`SmartWalletFinanceDB`)

```mermaid
erDiagram
    USERS ||--o{ ENTRIES : records

    USERS {
        INT UserId PK
        NVARCHAR(100) DisplayName
        NVARCHAR(255) Email UK
        NVARCHAR(255) PasswordHash
        DATETIME2 CreatedAt
    }

    ENTRIES {
        INT EntryId PK
        INT UserId FK
        NVARCHAR(100) Title
        VARCHAR(20) WalletType "Cash | Bank | Card"
        VARCHAR(10) EntryType "Income | Expense"
        DECIMAL(12_2) Amount "> 0"
        DATE EntryDate
        DATETIME2 CreatedAt
    }
```

## Relationship
- `Users` → `Entries` (`1 : N`): One user owns many wallet entries via `Entries.UserId` referencing `Users.UserId`.
