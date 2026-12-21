"""Financial summaries and reports service."""

import calendar
from decimal import Decimal, ROUND_HALF_UP

from app.data.ledger_dao import LedgerDAO
from app.data.wallet_dao import WalletDAO
from app.logic.cap_service import CapService
from app.logic.validators import month_range


class AnalyticsService:
    def __init__(
        self,
        ledger_dao: LedgerDAO | None = None,
        wallet_dao: WalletDAO | None = None,
        cap_service: CapService | None = None,
    ) -> None:
        self.ledger_dao = ledger_dao or LedgerDAO()
        self.wallet_dao = wallet_dao or WalletDAO()
        self.cap_service = cap_service or CapService(ledger_dao=self.ledger_dao)

    def get_overview(self, user_id: int, year: int, month: int) -> dict:
        start, end_excl = month_range(year, month)
        totals = self.ledger_dao.get_period_totals(user_id, start, end_excl)
        income = totals["Income"]
        expense = totals["Expense"]
        net_flow = income - expense

        wallets = self.wallet_dao.list_with_balances(user_id)
        combined_balance = sum((w.current_balance for w in wallets), Decimal("0.00"))
        cap_progress = self.cap_service.get_cap_progress(user_id, year, month, spent_amount=expense)
        recent_entries = self.ledger_dao.list_recent(user_id, limit=5)

        return {
            "year": year,
            "month": month,
            "month_name": calendar.month_name[month],
            "total_income": income,
            "total_expense": expense,
            "net_flow": net_flow,
            "combined_balance": combined_balance,
            "wallets": wallets,
            "cap_progress": cap_progress,
            "recent_entries": recent_entries,
        }

    def get_reports(self, user_id: int, year: int, month: int) -> dict:
        start, end_excl = month_range(year, month)
        raw_cats = self.ledger_dao.get_category_breakdown(user_id, start, end_excl)
        wallet_summary = self.ledger_dao.get_wallet_period_summary(user_id, start, end_excl)
        annual_raw = self.ledger_dao.get_annual_trend(user_id, year)

        inc_rows = [r for r in raw_cats if r["polarity"] == "Income"]
        exp_rows = [r for r in raw_cats if r["polarity"] == "Expense"]
        inc_total = sum((r["total_amount"] for r in inc_rows), Decimal("0.00"))
        exp_total = sum((r["total_amount"] for r in exp_rows), Decimal("0.00"))

        def with_shares(items: list[dict], total: Decimal) -> list[dict]:
            out = []
            for item in items:
                pct = (
                    ((item["total_amount"] / total) * Decimal("100")).quantize(
                        Decimal("0.1"), rounding=ROUND_HALF_UP
                    )
                    if total > Decimal("0.00")
                    else Decimal("0.0")
                )
                out.append({**item, "share_percent": pct})
            return out

        annual_trend = [
            {
                "month": r["month"],
                "month_name": calendar.month_abbr[r["month"]],
                "income": r["income"],
                "expense": r["expense"],
                "net_flow": r["income"] - r["expense"],
            }
            for r in annual_raw
        ]

        return {
            "year": year,
            "month": month,
            "month_name": calendar.month_name[month],
            "income_total": inc_total,
            "expense_total": exp_total,
            "net_flow": inc_total - exp_total,
            "income_items": with_shares(inc_rows, inc_total),
            "expense_items": with_shares(exp_rows, exp_total),
            "wallet_summary": wallet_summary,
            "annual_trend": annual_trend,
        }
