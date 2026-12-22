"""Simple end-to-end test for PocketVault (runs against SQL Server)."""

import uuid
import pytest
from app.app import app
from app.db import get_connection, init_db


@pytest.fixture(scope="module", autouse=True)
def setup_database():
    init_db()


def test_register_login_add_and_delete_entry():
    app.config["TESTING"] = True
    client = app.test_client()
    email = f"pvsimple_{uuid.uuid4().hex[:8]}@example.com"

    try:
        assert client.get("/", follow_redirects=False).status_code == 302

        client.post(
            "/register",
            data={
                "display_name": "PocketVault Simple",
                "email": email,
                "password": "password123",
                "confirm_password": "password123",
            },
        )
        login_res = client.post(
            "/login",
            data={"email": email, "password": "password123"},
            follow_redirects=True,
        )
        assert login_res.status_code == 200
        assert b"Wallet Overview" in login_res.data
        assert b"Total Balance in Foreign Currencies" in login_res.data

        client.post(
            "/add",
            data={
                "title": "Salary Deposit",
                "wallet_type": "Bank",
                "entry_type": "Income",
                "amount": "8000.00",
                "entry_date": "2026-12-01",
            },
        )
        client.post(
            "/add",
            data={
                "title": "Groceries",
                "wallet_type": "Cash",
                "entry_type": "Expense",
                "amount": "500.00",
                "entry_date": "2026-12-02",
            },
        )

        ov = client.get("/")
        assert b"7500.00 EGP" in ov.data
        assert b"8000.00 EGP" in ov.data
        assert b"-500.00 EGP" in ov.data
        assert b"Total Income" in ov.data
        assert b"Total Expenses" in ov.data
        assert b"500.00 EGP" in ov.data

        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT EntryId FROM Entries WHERE Title = ? ORDER BY EntryId DESC", ("Groceries",))
            entry_id = cur.fetchone().EntryId

        del_res = client.post(f"/delete/{entry_id}", follow_redirects=True)
        assert b"Entry deleted." in del_res.data
    finally:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT UserId FROM Users WHERE Email = ?", (email,))
            row = cur.fetchone()
            if row:
                cur.execute("DELETE FROM Entries WHERE UserId = ?", (row.UserId,))
                cur.execute("DELETE FROM Users WHERE UserId = ?", (row.UserId,))
            conn.commit()
