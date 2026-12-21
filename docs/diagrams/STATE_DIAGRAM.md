# State Diagrams
## Smart Wallet & Personal Budget Tracker (`PocketVault`)

## 1. Monthly Spending Cap State (`FR-CAP-02`)

```mermaid
stateDiagram-v2
    [*] --> Unset : No MonthlyCap configured for month
    Unset --> WithinBudget : User sets cap (spent / cap < 80%)
    Unset --> ApproachingCap : User sets cap (80% <= spent / cap <= 100%)
    Unset --> OverCap : User sets cap (spent / cap > 100%)

    WithinBudget --> ApproachingCap : Expense added or cap reduced (80%..100%)
    WithinBudget --> OverCap : Expense added or cap reduced (> 100%)

    ApproachingCap --> WithinBudget : Expense deleted/reduced or cap raised (< 80%)
    ApproachingCap --> OverCap : Expense added or cap reduced (> 100%)

    OverCap --> ApproachingCap : Expense deleted/reduced or cap raised (80%..100%)
    OverCap --> WithinBudget : Expense deleted/reduced or cap raised (< 80%)

    WithinBudget --> [*] : Cap deleted
    ApproachingCap --> [*] : Cap deleted
    OverCap --> [*] : Cap deleted
```

## 2. User Session State (`FR-AUTH-01`..`05`)

```mermaid
stateDiagram-v2
    [*] --> Anonymous
    Anonymous --> Authenticated : Valid login (session rotated)
    Anonymous --> Anonymous : Invalid credentials / registration error
    Authenticated --> Authenticated : Access wallets, categories, ledger, caps, reports
    Authenticated --> Anonymous : Sign out (session cleared)
```
