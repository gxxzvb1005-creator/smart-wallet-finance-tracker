# Presentation & Live Demonstration Checklist
## Smart Wallet & Personal Budget Tracker (`PocketVault`)

---

## 1. Pre-Demo Steps

- [ ] Ensure `MSSQLSERVER` Windows service is **Running**.
- [ ] Verify `.env` exists with `DB_NAME=SmartWalletFinanceDB` and a valid `SECRET_KEY`.
- [ ] Run schema check and automated tests:
  ```powershell
  python -m flask --app run.py init-db
  python -m pytest -v
  ```
- [ ] Launch server:
  ```powershell
  python run.py
  ```
- [ ] Open `http://127.0.0.1:5000`.

---

## 2. Live Demo Flow

1. **Auth (`FR-AUTH`):** Register a user on `/register` and sign in on `/login`; note hashed passwords in `dbo.Users`.
2. **Wallets (`FR-WAL`, `BR-04`):** Add `Main Cash` (`Cash`, opening `1000.00`) and `Bank Card` (`Card`, opening `0.00`).
3. **Categories (`FR-CAT`):** Add `Salary` (`Income`) and `Groceries` / `Rent` (`Expense`).
4. **Ledger (`FR-LED`, `BR-03`):** Record an income and an expense; observe wallet balances recalculating dynamically and category options filtering by polarity.
5. **Referential Protection (`BR-02`):** Show that referenced wallets/categories cannot be deleted while ledger entries link to them.
6. **Monthly Caps (`FR-CAP`, `BR-01`):** Set an overall monthly cap so status displays `Within Budget` / `Approaching Cap` / `Over Cap`.
7. **Reports (`FR-REP`):** Inspect Category Breakdown, Wallet Activity, and 12-Month Annual Cash Flow on `/reports/`.
