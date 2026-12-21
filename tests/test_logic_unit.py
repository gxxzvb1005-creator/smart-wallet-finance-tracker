"""Unit tests for PocketVault logic services."""

from datetime import date
from decimal import Decimal
import pytest

from app.domain import Category, LedgerEntry, User, Wallet
from app.logic.analytics_service import AnalyticsService
from app.logic.auth_service import AuthService
from app.logic.cap_service import CapService
from app.logic.category_service import CategoryService
from app.logic.exceptions import DomainValidationError, ResourceNotFoundError
from app.logic.ledger_service import LedgerService
from app.logic.validators import parse_decimal
from app.logic.wallet_service import WalletService


class FakeUserDAO:
    def __init__(self):
        self.rows: list[User] = []
        self._id = 1

    def get_by_email(self, email: str):
        return next((u for u in self.rows if u.email == email), None)

    def create(self, display_name: str, email: str, password_hash: str) -> User:
        u = User(self._id, display_name, email, password_hash)
        self._id += 1
        self.rows.append(u)
        return u


class FakeWalletDAO:
    def __init__(self, referenced: set[int] | None = None, ledger_dao=None):
        self.rows: list[Wallet] = []
        self.referenced = referenced or set()
        self.ledger_dao = ledger_dao
        self._id = 1

    def list_with_balances(self, user_id: int):
        out = []
        for w in self.rows:
            if w.user_id != user_id:
                continue
            inc = Decimal("0.00")
            exp = Decimal("0.00")
            if self.ledger_dao:
                inc = sum((e.amount for e in self.ledger_dao.rows if e.wallet_id == w.wallet_id and e.polarity == "Income"), Decimal("0.00"))
                exp = sum((e.amount for e in self.ledger_dao.rows if e.wallet_id == w.wallet_id and e.polarity == "Expense"), Decimal("0.00"))
            out.append(
                Wallet(
                    w.wallet_id, w.user_id, w.wallet_name, w.wallet_type,
                    w.opening_balance, w.opening_balance + inc - exp, inc, exp, w.wallet_id in self.referenced
                )
            )
        return out

    def get_by_id_and_user(self, wallet_id: int, user_id: int):
        return next((w for w in self.rows if w.wallet_id == wallet_id and w.user_id == user_id), None)

    def exists_by_name(self, user_id: int, wallet_name: str, exclude_id=None):
        return any(w.user_id == user_id and w.wallet_name.lower() == wallet_name.lower() and w.wallet_id != exclude_id for w in self.rows)

    def is_referenced(self, wallet_id: int, user_id: int):
        return wallet_id in self.referenced

    def create(self, user_id: int, wallet_name: str, wallet_type: str, opening_balance: Decimal):
        w = Wallet(self._id, user_id, wallet_name, wallet_type, opening_balance, opening_balance)
        self._id += 1
        self.rows.append(w)
        return w

    def update(self, wallet_id, user_id, wallet_name, wallet_type, opening_balance):
        w = self.get_by_id_and_user(wallet_id, user_id)
        if not w:
            return False
        w.wallet_name = wallet_name
        w.wallet_type = wallet_type
        w.opening_balance = opening_balance
        return True

    def delete(self, wallet_id: int, user_id: int):
        before = len(self.rows)
        self.rows = [w for w in self.rows if not (w.wallet_id == wallet_id and w.user_id == user_id)]
        return len(self.rows) < before


class FakeCategoryDAO:
    def __init__(self, referenced: set[int] | None = None):
        self.rows: list[Category] = []
        self.referenced = referenced or set()
        self._id = 1

    def list_by_user(self, user_id: int, polarity=None):
        return [c for c in self.rows if c.user_id == user_id and (polarity is None or c.polarity == polarity)]

    def get_by_id_and_user(self, category_id: int, user_id: int):
        return next((c for c in self.rows if c.category_id == category_id and c.user_id == user_id), None)

    def exists_by_name_and_polarity(self, user_id: int, name: str, polarity: str, exclude_id=None):
        return any(c.user_id == user_id and c.category_name.lower() == name.lower() and c.polarity == polarity and c.category_id != exclude_id for c in self.rows)

    def is_referenced(self, category_id: int, user_id: int):
        return category_id in self.referenced

    def create(self, user_id: int, name: str, polarity: str):
        c = Category(self._id, user_id, name, polarity)
        self._id += 1
        self.rows.append(c)
        return c

    def rename(self, category_id: int, user_id: int, name: str):
        c = self.get_by_id_and_user(category_id, user_id)
        if not c:
            return False
        c.category_name = name
        return True

    def delete(self, category_id: int, user_id: int):
        before = len(self.rows)
        self.rows = [c for c in self.rows if not (c.category_id == category_id and c.user_id == user_id)]
        return len(self.rows) < before


class FakeLedgerDAO:
    def __init__(self):
        self.rows: list[LedgerEntry] = []
        self._id = 1

    def list_filtered(self, user_id, start_date=None, end_date_exclusive=None, polarity=None, wallet_id=None, category_id=None):
        return [e for e in self.rows if e.user_id == user_id]

    def list_recent(self, user_id: int, limit: int = 5):
        return [e for e in self.rows if e.user_id == user_id][:limit]

    def get_by_id_and_user(self, entry_id: int, user_id: int):
        return next((e for e in self.rows if e.entry_id == entry_id and e.user_id == user_id), None)

    def get_period_totals(self, user_id: int, start_date: date, end_date_exclusive: date):
        inc = sum((e.amount for e in self.rows if e.user_id == user_id and e.polarity == "Income" and start_date <= e.entry_date < end_date_exclusive), Decimal("0.00"))
        exp = sum((e.amount for e in self.rows if e.user_id == user_id and e.polarity == "Expense" and start_date <= e.entry_date < end_date_exclusive), Decimal("0.00"))
        return {"Income": inc, "Expense": exp}

    def get_category_breakdown(self, user_id, start_date, end_date_exclusive):
        return []

    def get_wallet_period_summary(self, user_id, start_date, end_date_exclusive):
        return []

    def get_annual_trend(self, user_id, year):
        return [{"month": m, "income": Decimal("0.00"), "expense": Decimal("0.00")} for m in range(1, 13)]

    def create(self, user_id, wallet_id, category_id, polarity, amount, entry_date, note):
        e = LedgerEntry(self._id, user_id, wallet_id, "W", category_id, "C", polarity, amount, entry_date, note)
        self._id += 1
        self.rows.append(e)
        return e

    def update(self, entry_id, user_id, wallet_id, category_id, polarity, amount, entry_date, note):
        return True

    def delete(self, entry_id, user_id):
        return True


class FakeCapDAO:
    def __init__(self):
        self.rows: list[dict] = []
        self._id = 1

    def get_by_period(self, user_id, year, month):
        return next((c for c in self.rows if c["user_id"] == user_id and c["cap_year"] == year and c["cap_month"] == month), None)

    def list_by_user(self, user_id):
        return [c for c in self.rows if c["user_id"] == user_id]

    def upsert(self, user_id, year, month, amount):
        existing = self.get_by_period(user_id, year, month)
        if existing:
            existing["cap_amount"] = amount
            return existing["cap_id"]
        cid = self._id
        self._id += 1
        self.rows.append({"cap_id": cid, "user_id": user_id, "cap_year": year, "cap_month": month, "cap_amount": amount})
        return cid

    def delete(self, cap_id, user_id):
        before = len(self.rows)
        self.rows = [c for c in self.rows if not (c["cap_id"] == cap_id and c["user_id"] == user_id)]
        return len(self.rows) < before


def test_decimal_validation():
    assert parse_decimal("250.5") == Decimal("250.50")
    assert parse_decimal("0", allow_zero=True) == Decimal("0.00")
    with pytest.raises(DomainValidationError):
        parse_decimal("0", allow_zero=False)
    with pytest.raises(DomainValidationError):
        parse_decimal("12.345")


def test_auth_registration_and_login():
    svc = AuthService(FakeUserDAO())
    u = svc.register("Sara Ali", "SARA@example.com", "SecretPass99", "SecretPass99")
    assert u.email == "sara@example.com"
    assert u.password_hash != "SecretPass99"
    assert svc.login("sara@example.com", "SecretPass99").user_id == u.user_id
    with pytest.raises(DomainValidationError):
        svc.login("sara@example.com", "Wrong")


def test_wallet_live_balance_and_delete_protection():
    ledger_dao = FakeLedgerDAO()
    wallet_dao = FakeWalletDAO(referenced={1}, ledger_dao=ledger_dao)
    w_svc = WalletService(wallet_dao)
    w1 = w_svc.create_wallet(1, "Cash", "Cash", "1000.00")
    w2 = w_svc.create_wallet(1, "Unused Bank", "Bank", "500.00")

    ledger_dao.create(1, w1.wallet_id, 1, "Expense", Decimal("250.00"), date(2026, 12, 5), None)
    balances = {w.wallet_id: w.current_balance for w in w_svc.list_wallets(1)}
    assert balances[w1.wallet_id] == Decimal("750.00")

    with pytest.raises(DomainValidationError):
        w_svc.delete_wallet(1, w1.wallet_id)
    w_svc.delete_wallet(1, w2.wallet_id)


def test_ledger_polarity_mismatch_and_cap_states():
    ledger_dao = FakeLedgerDAO()
    wallet_dao = FakeWalletDAO(ledger_dao=ledger_dao)
    cat_dao = FakeCategoryDAO()
    cap_dao = FakeCapDAO()

    w = wallet_dao.create(1, "Main Card", "Card", Decimal("5000.00"))
    inc_c = cat_dao.create(1, "Salary", "Income")
    exp_c = cat_dao.create(1, "Food", "Expense")

    l_svc = LedgerService(ledger_dao, wallet_dao, cat_dao)
    with pytest.raises(DomainValidationError):
        l_svc.create_entry(1, w.wallet_id, inc_c.category_id, "Expense", "100", "2026-12-01")

    l_svc.create_entry(1, w.wallet_id, exp_c.category_id, "Expense", "700.00", "2026-12-02")
    cap_svc = CapService(cap_dao, ledger_dao)
    cap_svc.set_monthly_cap(1, 2026, 12, "1000.00")
    assert cap_svc.get_cap_progress(1, 2026, 12).status == "Within Budget"

    l_svc.create_entry(1, w.wallet_id, exp_c.category_id, "Expense", "150.00", "2026-12-05")
    assert cap_svc.get_cap_progress(1, 2026, 12).status == "Approaching Cap"

    l_svc.create_entry(1, w.wallet_id, exp_c.category_id, "Expense", "300.00", "2026-12-10")
    prog = cap_svc.get_cap_progress(1, 2026, 12)
    assert prog.status == "Over Cap"
    assert prog.remaining_amount == Decimal("-150.00")

    overview = AnalyticsService(ledger_dao, wallet_dao, cap_svc).get_overview(1, 2026, 12)
    assert overview["combined_balance"] == Decimal("3850.00")
    with pytest.raises(ResourceNotFoundError):
        l_svc.get_entry(2, 1)
