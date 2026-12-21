# Class Diagram
## Smart Wallet & Personal Budget Tracker (`PocketVault`)

```mermaid
classDiagram
    class User {
        +int user_id
        +str display_name
        +str email
        +str password_hash
        +datetime created_at
    }

    class Wallet {
        +int wallet_id
        +int user_id
        +str wallet_name
        +str wallet_type
        +Decimal opening_balance
        +Decimal current_balance
        +bool is_in_use
    }

    class Category {
        +int category_id
        +int user_id
        +str category_name
        +str polarity
        +bool is_in_use
    }

    class LedgerEntry {
        +int entry_id
        +int user_id
        +int wallet_id
        +str wallet_name
        +int category_id
        +str category_name
        +str polarity
        +Decimal amount
        +date entry_date
        +str note
    }

    class MonthlyCapProgress {
        +int cap_id
        +int cap_year
        +int cap_month
        +Decimal cap_amount
        +Decimal spent_amount
        +Decimal remaining_amount
        +Decimal utilization_percent
        +str status
    }

    class AuthService {
        +register(display_name, email, password, confirm_password) User
        +login(email, password) User
    }

    class WalletService {
        +list_wallets(user_id) List~Wallet~
        +create_wallet(user_id, name, wallet_type, opening_balance) Wallet
        +update_wallet(user_id, wallet_id, name, wallet_type, opening_balance) void
        +delete_wallet(user_id, wallet_id) void
    }

    class CategoryService {
        +list_categories(user_id, polarity) List~Category~
        +create_category(user_id, name, polarity) Category
        +rename_category(user_id, category_id, new_name) void
        +delete_category(user_id, category_id) void
    }

    class LedgerService {
        +list_entries(user_id, filters) List~LedgerEntry~
        +create_entry(user_id, data) LedgerEntry
        +update_entry(user_id, entry_id, data) void
        +delete_entry(user_id, entry_id) void
    }

    class CapService {
        +get_cap_progress(user_id, year, month, spent) MonthlyCapProgress
        +set_monthly_cap(user_id, year, month, amount) void
        +delete_monthly_cap(user_id, cap_id) void
    }

    class AnalyticsService {
        +get_overview(user_id, year, month) dict
        +get_reports(user_id, year, month) dict
    }

    User "1" --> "0..*" Wallet
    User "1" --> "0..*" Category
    User "1" --> "0..*" LedgerEntry
    Wallet "1" --> "0..*" LedgerEntry
    Category "1" --> "0..*" LedgerEntry
    CapService ..> MonthlyCapProgress : produces
    AnalyticsService --> WalletService
    AnalyticsService --> CapService
    AnalyticsService --> LedgerService
```
