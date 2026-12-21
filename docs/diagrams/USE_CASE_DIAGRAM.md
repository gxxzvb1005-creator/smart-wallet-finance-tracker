# Use Case Diagram
## Smart Wallet & Personal Budget Tracker (`PocketVault`)

```mermaid
flowchart LR
    Visitor(["Visitor"])
    Member(["Authenticated User"])

    subgraph PocketVault["PocketVault System"]
        UC1(["UC-01: Register Account"])
        UC2(["UC-02: Sign In"])
        UC3(["UC-03: Sign Out"])
        UC4(["UC-04: Manage Wallets\n(Create / Edit / Delete / View Balances)"])
        UC5(["UC-05: Manage Categories\n(Create / Rename / Delete)"])
        UC6(["UC-06: Record Ledger Entry"])
        UC7(["UC-07: View & Filter Ledger Entries"])
        UC8(["UC-08: Edit or Delete Ledger Entry"])
        UC9(["UC-09: Set / Remove Monthly Spending Cap"])
        UC10(["UC-10: View Overview & Cap Progress"])
        UC11(["UC-11: View Category, Wallet & Annual Reports"])
        UC_Auth(["Verify Session & Ownership"])
    end

    Visitor --> UC1
    Visitor --> UC2

    Member --> UC3
    Member --> UC4
    Member --> UC5
    Member --> UC6
    Member --> UC7
    Member --> UC8
    Member --> UC9
    Member --> UC10
    Member --> UC11

    UC4 -.->|"<<include>>"| UC_Auth
    UC5 -.->|"<<include>>"| UC_Auth
    UC6 -.->|"<<include>>"| UC_Auth
    UC7 -.->|"<<include>>"| UC_Auth
    UC8 -.->|"<<include>>"| UC_Auth
    UC9 -.->|"<<include>>"| UC_Auth
    UC10 -.->|"<<include>>"| UC_Auth
    UC11 -.->|"<<include>>"| UC_Auth
```
