"""End-to-end SQL Server integration tests for PocketVault."""

import uuid
import pyodbc
import pytest

from app import create_app


@pytest.fixture()
def app():
    return create_app({"TESTING": True, "WTF_CSRF_ENABLED": True})


def _cleanup(conn_str: str, emails: list[str]) -> None:
    with pyodbc.connect(conn_str, autocommit=False) as conn:
        cur = conn.cursor()
        for email in emails:
            cur.execute("SELECT UserId FROM dbo.Users WHERE Email = ?", (email,))
            row = cur.fetchone()
            if row:
                uid = row.UserId
                cur.execute("DELETE FROM dbo.MonthlyCaps WHERE UserId = ?", (uid,))
                cur.execute("DELETE FROM dbo.LedgerEntries WHERE UserId = ?", (uid,))
                cur.execute("DELETE FROM dbo.Categories WHERE UserId = ?", (uid,))
                cur.execute("DELETE FROM dbo.Wallets WHERE UserId = ?", (uid,))
                cur.execute("DELETE FROM dbo.Users WHERE UserId = ?", (uid,))
        conn.commit()


def _csrf_from(html: bytes) -> str:
    text = html.decode("utf-8")
    marker = 'name="csrf_token" value="'
    return text.split(marker, 1)[1].split('"', 1)[0]


def test_pocketvault_sqlserver_e2e_and_isolation(app):
    suffix = uuid.uuid4().hex[:8]
    email_a = f"pva_{suffix}@example.com"
    email_b = f"pvb_{suffix}@example.com"
    conn_str = app.config["DB_CONNECTION_STRING"]

    try:
        ca = app.test_client()
        cb = app.test_client()

        # Unauthenticated guard
        assert ca.get("/", follow_redirects=False).status_code == 302

        # Missing CSRF returns 400
        assert ca.post("/login", data={"email": email_a, "password": "Password123"}).status_code == 400

        # Register & login User A
        token = _csrf_from(ca.get("/register").data)
        reg = ca.post(
            "/register",
            data={
                "csrf_token": token,
                "display_name": "PocketVault User A",
                "email": email_a,
                "password": "Password123",
                "confirm_password": "Password123",
            },
            follow_redirects=True,
        )
        assert b"Account created" in reg.data

        token = _csrf_from(ca.get("/login").data)
        login_res = ca.post(
            "/login",
            data={"csrf_token": token, "email": email_a, "password": "Password123"},
            follow_redirects=True,
        )
        assert b"Overview" in login_res.data

        # Refresh CSRF token after login session rotation
        token = _csrf_from(ca.get("/wallets/").data)

        # Create wallets & categories
        ca.post("/wallets/create", data={"csrf_token": token, "wallet_name": "Cash Wallet", "wallet_type": "Cash", "opening_balance": "1000.00"})
        ca.post("/wallets/create", data={"csrf_token": token, "wallet_name": "Temp ' OR 1=1 --", "wallet_type": "Bank", "opening_balance": "0.00"})
        ca.post("/categories/create", data={"csrf_token": token, "category_name": "Salary", "polarity": "Income"})
        ca.post("/categories/create", data={"csrf_token": token, "category_name": "Rent", "polarity": "Expense"})

        with pyodbc.connect(conn_str) as conn:
            cur = conn.cursor()
            cur.execute("SELECT UserId, PasswordHash FROM dbo.Users WHERE Email = ?", (email_a,))
            u_row = cur.fetchone()
            assert u_row.PasswordHash != "Password123"
            uid_a = u_row.UserId
            cur.execute("SELECT WalletId, WalletName FROM dbo.Wallets WHERE UserId = ?", (uid_a,))
            wallets = {r.WalletName: r.WalletId for r in cur.fetchall()}
            cur.execute("SELECT CategoryId, CategoryName FROM dbo.Categories WHERE UserId = ?", (uid_a,))
            cats = {r.CategoryName: r.CategoryId for r in cur.fetchall()}

        # Record income & expense
        ca.post(
            "/ledger/new",
            data={
                "csrf_token": token,
                "polarity": "Income",
                "wallet_id": str(wallets["Cash Wallet"]),
                "category_id": str(cats["Salary"]),
                "amount": "10000.00",
                "entry_date": "2026-12-01",
                "note": "Monthly pay",
            },
        )
        ca.post(
            "/ledger/new",
            data={
                "csrf_token": token,
                "polarity": "Expense",
                "wallet_id": str(wallets["Cash Wallet"]),
                "category_id": str(cats["Rent"]),
                "amount": "4500.00",
                "entry_date": "2026-12-05",
                "note": "Apt rent",
            },
        )

        # Referenced wallet delete blocked; unused SQL-injection-like wallet deletes cleanly
        blocked_w = ca.post(
            f"/wallets/{wallets['Cash Wallet']}/delete",
            data={"csrf_token": token},
            follow_redirects=True,
        )
        assert b"Cannot delete this wallet" in blocked_w.data

        temp_wid = wallets["Temp ' OR 1=1 --"]
        ok_w = ca.post(f"/wallets/{temp_wid}/delete", data={"csrf_token": token}, follow_redirects=True)
        assert b"Wallet deleted." in ok_w.data

        # Monthly cap + overview + reports
        ca.post(
            "/caps/save",
            data={"csrf_token": token, "year": "2026", "month": "12", "cap_amount": "5000.00"},
        )
        ov = ca.get("/?year=2026&month=12")
        assert b"6,500.00 EGP" in ov.data  # 1000 + 10000 - 4500
        assert b"Approaching Cap (90.0%)" in ov.data

        rep = ca.get("/reports/?year=2026&month=12")
        assert rep.status_code == 200
        assert b"Rent" in rep.data

        # User B isolation check
        tb = _csrf_from(cb.get("/register").data)
        cb.post(
            "/register",
            data={
                "csrf_token": tb,
                "display_name": "PocketVault User B",
                "email": email_b,
                "password": "Password123",
                "confirm_password": "Password123",
            },
        )
        tb = _csrf_from(cb.get("/login").data)
        cb.post("/login", data={"csrf_token": tb, "email": email_b, "password": "Password123"})

        with pyodbc.connect(conn_str) as conn:
            cur = conn.cursor()
            cur.execute("SELECT TOP 1 EntryId FROM dbo.LedgerEntries WHERE UserId = ?", (uid_a,))
            entry_a_id = cur.fetchone().EntryId

        iso = cb.get(f"/ledger/{entry_a_id}/edit", follow_redirects=True)
        assert b"Ledger entry not found." in iso.data
    finally:
        _cleanup(conn_str, [email_a, email_b])
