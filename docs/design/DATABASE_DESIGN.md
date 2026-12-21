# Database Design Specification
## Smart Wallet & Personal Budget Tracker (`SmartWalletFinanceDB`)

| Metadata | Details |
| :--- | :--- |
| **Document Version** | `1.0` |
| **Database Engine** | Microsoft SQL Server Developer Edition |
| **Aligned Artifacts** | `SRS.md` v1.0, `ERD.md` v1.0 |

---

## 1. Design Principles

- **Third Normal Form (3NF):** Atomic surrogate keys (`IDENTITY(1,1)`), zero transitive dependencies, and derived balances/spending computed dynamically via SQL aggregations.
- **Referential Protection (`BR-02`):** `ON DELETE NO ACTION` on all foreign keys so referenced wallets and categories cannot be removed while ledger entries depend on them.
- **SARGable Date Queries:** Monthly summaries and cap aggregations filter `EntryDate >= ? AND EntryDate < ?` to leverage non-clustered index seeks on `dbo.LedgerEntries`.

---

## 2. Tables Overview

1. `dbo.Users` (`UserId` PK, `DisplayName`, `Email` UNIQUE, `PasswordHash`, `CreatedAt`)
2. `dbo.Wallets` (`WalletId` PK, `UserId` FK, `WalletName`, `WalletType` CHECK `Cash/Bank/Card`, `OpeningBalance >= 0`, `CreatedAt`, UNIQUE `(UserId, WalletName)`)
3. `dbo.Categories` (`CategoryId` PK, `UserId` FK, `CategoryName`, `Polarity` CHECK `Income/Expense`, `CreatedAt`, UNIQUE `(UserId, CategoryName, Polarity)`)
4. `dbo.LedgerEntries` (`EntryId` PK, `UserId` FK, `WalletId` FK, `CategoryId` FK, `Polarity` CHECK `Income/Expense`, `Amount > 0`, `EntryDate`, `Note`, `CreatedAt`, `UpdatedAt`)
5. `dbo.MonthlyCaps` (`CapId` PK, `UserId` FK, `CapYear`, `CapMonth`, `CapAmount > 0`, `CreatedAt`, `UpdatedAt`, UNIQUE `(UserId, CapYear, CapMonth)`)
