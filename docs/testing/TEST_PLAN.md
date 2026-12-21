# Test Plan & Defect Tracking Log
## Smart Wallet & Personal Budget Tracker (`PocketVault`)

| Metadata | Details |
| :--- | :--- |
| **Document Version** | `1.0 (Executed — Automated Unit & SQL Server Integration Run)` |
| **Aligned SRS Baseline** | `docs/requirements/SRS.md` v1.0 |
| **Latest Test Run** | `python -m pytest -v` → **5 passed in 1.69s** (`tests/test_logic_unit.py` & `tests/test_sqlserver_e2e.py`) |

---

## 1. Test Cases & Execution Results

| Test ID | Scenario | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| **TC-AUTH-01** | Register, hash password, login & CSRF enforcement | User persisted with hashed password; missing CSRF returns `400`; unauthenticated `/` redirects `302` | Verified in `test_pocketvault_sqlserver_e2e_and_isolation` & `test_auth_registration_and_login` | **Passed** |
| **TC-AUTH-02** | Cross-user data isolation | User B cannot view/edit User A's ledger entry | Verified (`"Ledger entry not found."`) in `test_pocketvault_sqlserver_e2e_and_isolation` | **Passed** |
| **TC-WAL-01** | Create wallet & dynamic balance calculation | `CurrentBalance = Opening + Income - Expense` | Verified `1000 + 10000 - 4500 = 6,500.00 EGP` on SQL Server & `1000 - 250 = 750.00` in unit test | **Passed** |
| **TC-WAL-02** | Referential protection on wallet deletion (`BR-02`) | Referenced wallet blocked; unused wallet deleted | Verified in `test_pocketvault_sqlserver_e2e_and_isolation` & `test_wallet_live_balance_and_delete_protection` | **Passed** |
| **TC-CAT-01** | Polarity consistency (`BR-03`) & decimal validation | Mismatched category polarity & >2 decimal places rejected | Verified in `test_decimal_validation` & `test_ledger_polarity_mismatch_and_cap_states` | **Passed** |
| **TC-CAP-01** | Monthly cap thresholds (`Within Budget`, `Approaching Cap`, `Over Cap`) | Transitions accurately as expenses change | Verified all 3 states in `test_ledger_polarity_mismatch_and_cap_states` & `Approaching Cap (90.0%)` on SQL Server | **Passed** |
| **TC-REP-01** | Reports & SQL injection literal safety | `/reports/` renders `200 OK`; `' OR 1=1 --` treated safely as text | Verified in `test_pocketvault_sqlserver_e2e_and_isolation` | **Passed** |
| **TC-UX-01** | Interactive browser & responsive layout check | Clean top-navbar layout & contrast on desktop/tablet/mobile | Automated smoke check verified; interactive browser inspection pending manual check | **Pending Manual Browser Check** |

---

## 2. Defect Tracking Log

| Defect ID | Related Area | Severity | Summary | Root Cause | Resolution | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| *None open* | — | — | All automated unit & SQL Server integration assertions passed on first execution | — | — | — |
