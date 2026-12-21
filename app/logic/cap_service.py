"""Monthly spending cap service."""

import calendar
from decimal import Decimal, ROUND_HALF_UP

from app.data.cap_dao import CapDAO
from app.data.ledger_dao import LedgerDAO
from app.domain.monthly_cap import MonthlyCapProgress
from app.logic.exceptions import ResourceNotFoundError
from app.logic.validators import month_range, parse_decimal, parse_period


class CapService:
    def __init__(self, cap_dao: CapDAO | None = None, ledger_dao: LedgerDAO | None = None) -> None:
        self.cap_dao = cap_dao or CapDAO()
        self.ledger_dao = ledger_dao or LedgerDAO()

    @staticmethod
    def classify_status(utilization_percent: Decimal) -> str:
        if utilization_percent > Decimal("100.0"):
            return "Over Cap"
        if utilization_percent >= Decimal("80.0"):
            return "Approaching Cap"
        return "Within Budget"

    def get_cap_progress(
        self,
        user_id: int,
        year: int,
        month: int,
        spent_amount: Decimal | None = None,
    ) -> MonthlyCapProgress | None:
        cap = self.cap_dao.get_by_period(user_id, year, month)
        if cap is None:
            return None

        if spent_amount is None:
            start, end_excl = month_range(year, month)
            totals = self.ledger_dao.get_period_totals(user_id, start, end_excl)
            spent_amount = totals["Expense"]

        cap_amount: Decimal = cap["cap_amount"]
        remaining = cap_amount - spent_amount
        utilization = ((spent_amount / cap_amount) * Decimal("100")).quantize(
            Decimal("0.1"), rounding=ROUND_HALF_UP
        )
        return MonthlyCapProgress(
            cap_id=cap["cap_id"],
            cap_year=year,
            cap_month=month,
            cap_amount=cap_amount,
            spent_amount=spent_amount,
            remaining_amount=remaining,
            utilization_percent=utilization,
            status=self.classify_status(utilization),
        )

    def list_caps_with_progress(self, user_id: int) -> list[dict]:
        caps = self.cap_dao.list_by_user(user_id)
        enriched = []
        for c in caps:
            progress = self.get_cap_progress(user_id, c["cap_year"], c["cap_month"])
            if progress:
                enriched.append(
                    {
                        "progress": progress,
                        "month_name": calendar.month_name[c["cap_month"]],
                    }
                )
        return enriched

    def set_monthly_cap(self, user_id: int, year_raw, month_raw, amount_raw) -> int:
        year, month = parse_period(year_raw, month_raw)
        amount = parse_decimal(amount_raw, "Monthly cap", allow_zero=False)
        return self.cap_dao.upsert(user_id, year, month, amount)

    def delete_cap(self, user_id: int, cap_id: int) -> None:
        deleted = self.cap_dao.delete(cap_id, user_id)
        if not deleted:
            raise ResourceNotFoundError("Monthly spending cap not found.")
