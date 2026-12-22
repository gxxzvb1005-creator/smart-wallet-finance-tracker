# Test Plan & Results
## Smart Wallet & Personal Budget Tracker (`PocketVault` — Simplified)

| Test ID | Scenario | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| **TC-01** | Unauthenticated `GET /` | Redirect `302` to `/login` | Verified in `tests/test_app.py` | **Passed** |
| **TC-02** | Register & Login | User persisted with hashed password; overview loads | Verified in `tests/test_app.py` | **Passed** |
| **TC-03** | Add Bank Income & Cash Expense | Shows Total `7500.00 EGP`, Bank `8000.00 EGP`, Cash `-500.00 EGP` | Verified in `tests/test_app.py` | **Passed** |
| **TC-04** | Delete Entry | Deletes row and flashes `"Entry deleted."` | Verified in `tests/test_app.py` | **Passed** |

Latest Run: `python -m pytest -v` → **1 passed in 1.15s**.
