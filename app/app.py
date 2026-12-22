"""PocketVault (Smart Wallet & Budget Tracker) — Simplified Flask App."""

from datetime import date
from decimal import Decimal, InvalidOperation
import json
import os
import urllib.request
from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from app.db import get_connection, init_db

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = os.getenv("SECRET_KEY") or "dev-secret-change-in-env"
CURRENCY = os.getenv("CURRENCY_CODE", "EGP")
WALLETS = ["Cash", "Bank", "Card"]

_db_ready = False


def ensure_db() -> None:
    global _db_ready
    if not _db_ready:
        init_db()
        _db_ready = True


def get_exchange_rates(base: str = "EGP") -> dict:
    """Fetch live exchange rates from open.er-api.com with an offline fallback."""
    url = f"https://open.er-api.com/v6/latest/{base}"
    try:
        with urllib.request.urlopen(url, timeout=4) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            rates = data.get("rates", {})
            return {
                "USD": round(float(rates.get("USD", 0.0200)), 4),
                "EUR": round(float(rates.get("EUR", 0.0190)), 4),
                "SAR": round(float(rates.get("SAR", 0.0750)), 4),
                "live": True,
            }
    except Exception:
        return {"USD": 0.0200, "EUR": 0.0190, "SAR": 0.0750, "live": False}


@app.before_request
def startup():
    ensure_db()


@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("overview"))

    if request.method == "POST":
        name = request.form.get("display_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        if len(name) < 2 or not email or len(password) < 6:
            flash("Enter a valid name, email, and password (min 6 chars).", "error")
            return render_template("auth/register.html", display_name=name, email=email)
        if password != confirm:
            flash("Passwords do not match.", "error")
            return render_template("auth/register.html", display_name=name, email=email)

        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT 1 AS Found FROM Users WHERE Email = ?", (email,))
            if cur.fetchone():
                flash("Email already exists.", "error")
                return render_template("auth/register.html", display_name=name, email=email)

            cur.execute(
                "INSERT INTO Users (DisplayName, Email, PasswordHash) VALUES (?, ?, ?)",
                (name, email, generate_password_hash(password)),
            )
            conn.commit()

        flash("Account created! Please sign in.", "success")
        return redirect(url_for("login"))

    return render_template("auth/register.html", display_name="", email="")


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("overview"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT UserId, DisplayName, PasswordHash FROM Users WHERE Email = ?",
                (email,),
            )
            user = cur.fetchone()

        if not user or not check_password_hash(user.PasswordHash, password):
            flash("Invalid email or password.", "error")
            return render_template("auth/login.html", email=email)

        session.clear()
        session["user_id"] = user.UserId
        session["display_name"] = user.DisplayName
        return redirect(url_for("overview"))

    return render_template("auth/login.html", email="")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Signed out.", "info")
    return redirect(url_for("login"))


@app.route("/")
def overview():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user_id = session["user_id"]
    wallet_filter = request.args.get("wallet", "").strip()

    with get_connection() as conn:
        cur = conn.cursor()
        sql = """
            SELECT EntryId, Title, WalletType, EntryType, Amount, EntryDate
            FROM Entries
            WHERE UserId = ?
        """
        params = [user_id]
        if wallet_filter in WALLETS:
            sql += " AND WalletType = ?"
            params.append(wallet_filter)
        sql += " ORDER BY EntryDate DESC, EntryId DESC"
        cur.execute(sql, tuple(params))
        entries = cur.fetchall()

        cur.execute(
            """
            SELECT
                WalletType,
                COALESCE(SUM(CASE WHEN EntryType = 'Income' THEN Amount ELSE -Amount END), 0) AS NetAmount
            FROM Entries
            WHERE UserId = ?
            GROUP BY WalletType
            """,
            (user_id,),
        )
        wallet_totals = {w: Decimal("0.00") for w in WALLETS}
        for row in cur.fetchall():
            wallet_totals[row.WalletType] = Decimal(str(row.NetAmount))

        cur.execute(
            """
            SELECT
                COALESCE(SUM(CASE WHEN EntryType = 'Income' THEN Amount ELSE 0 END), 0) AS TotalIncome,
                COALESCE(SUM(CASE WHEN EntryType = 'Expense' THEN Amount ELSE 0 END), 0) AS TotalExpense
            FROM Entries
            WHERE UserId = ?
            """,
            (user_id,),
        )
        totals = cur.fetchone()
        total_income = Decimal(str(totals.TotalIncome))
        total_expense = Decimal(str(totals.TotalExpense))

    total_balance = sum(wallet_totals.values(), Decimal("0.00"))

    rates = get_exchange_rates(CURRENCY)
    converted = {
        code: (total_balance * Decimal(str(rates[code]))).quantize(Decimal("0.01"))
        for code in ("USD", "EUR", "SAR")
    }

    return render_template(
        "overview/index.html",
        entries=entries,
        wallet_totals=wallet_totals,
        total_income=total_income,
        total_expense=total_expense,
        total_balance=total_balance,
        rates=rates,
        converted=converted,
        wallets=WALLETS,
        wallet_filter=wallet_filter,
        today=date.today().isoformat(),
        currency=CURRENCY,
    )


@app.route("/add", methods=["POST"])
def add_entry():
    if "user_id" not in session:
        return redirect(url_for("login"))

    title = request.form.get("title", "").strip()
    wallet = request.form.get("wallet_type", "").strip()
    entry_type = request.form.get("entry_type", "").strip()
    entry_date = request.form.get("entry_date", "").strip()
    raw_amount = request.form.get("amount", "").strip()

    try:
        amount = Decimal(raw_amount)
    except InvalidOperation:
        amount = Decimal("0")

    if not title or wallet not in WALLETS or entry_type not in ("Income", "Expense") or amount <= 0 or not entry_date:
        flash("Please fill in valid entry details and a positive amount.", "error")
        return redirect(url_for("overview"))

    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO Entries (UserId, Title, WalletType, EntryType, Amount, EntryDate)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (session["user_id"], title, wallet, entry_type, float(amount), entry_date),
        )
        conn.commit()

    flash("Entry saved.", "success")
    return redirect(url_for("overview"))


@app.route("/delete/<int:entry_id>", methods=["POST"])
def delete_entry(entry_id: int):
    if "user_id" not in session:
        return redirect(url_for("login"))

    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "DELETE FROM Entries WHERE EntryId = ? AND UserId = ?",
            (entry_id, session["user_id"]),
        )
        conn.commit()

    flash("Entry deleted.", "info")
    return redirect(url_for("overview"))


if __name__ == "__main__":
    ensure_db()
    app.run(host="127.0.0.1", port=5000, debug=True)
