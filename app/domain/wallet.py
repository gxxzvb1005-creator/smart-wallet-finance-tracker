"""Wallet domain entity."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass(slots=True)
class Wallet:
    wallet_id: int
    user_id: int
    wallet_name: str
    wallet_type: str
    opening_balance: Decimal
    current_balance: Decimal = Decimal("0.00")
    total_income: Decimal = Decimal("0.00")
    total_expense: Decimal = Decimal("0.00")
    is_in_use: bool = False
    created_at: datetime | None = None
