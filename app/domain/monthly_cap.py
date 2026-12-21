"""MonthlyCapProgress domain entity."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(slots=True)
class MonthlyCapProgress:
    cap_id: int
    cap_year: int
    cap_month: int
    cap_amount: Decimal
    spent_amount: Decimal
    remaining_amount: Decimal
    utilization_percent: Decimal
    status: str  # "Within Budget", "Approaching Cap", or "Over Cap"
