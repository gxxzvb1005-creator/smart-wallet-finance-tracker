# Activity Diagrams
## Smart Wallet & Personal Budget Tracker (`PocketVault`)

## 1. Record Ledger Entry & Update Live Wallet Balance (`FR-LED-01`, `BR-03`, `BR-04`)

```mermaid
flowchart TD
    Start(["Start: Open New Entry Form"]) --> Auth{"Session active?"}
    Auth -- No --> ToLogin["Redirect to /login"] --> Stop(["End"])
    Auth -- Yes --> Load["Load User Wallets & Categories"]
    Load --> Input["User enters Polarity, Wallet, Category, Amount, Date, Note"]
    Input --> Valid{"Valid Amount > 0,\nValid Date & Note?"}
    Valid -- No --> Err1["Display field validation error"] --> Input
    Valid -- Yes --> Match{"Wallet owned by user AND\nCategory.Polarity == Entry.Polarity?"}
    Match -- No --> Err2["Display ownership or polarity error"] --> Input
    Match -- Yes --> Save["Insert row in dbo.LedgerEntries and commit"]
    Save --> Refresh["Redirect to /ledger\n(Wallet balances & Monthly Cap recalculate dynamically)"] --> Stop
```

## 2. Delete Wallet or Category with Referential Protection (`BR-02`)

```mermaid
flowchart TD
    Start(["Start: Click Delete Wallet / Category"]) --> Confirm{"User confirms?"}
    Confirm -- No --> EndNo(["End"])
    Confirm -- Yes --> CheckRef{"Any LedgerEntries\nreference this record?"}
    CheckRef -- Yes --> Block["Block deletion with message:\nCannot delete record in use"] --> EndNo
    CheckRef -- No --> Delete["Execute parameterized DELETE and commit"] --> EndNo
```
