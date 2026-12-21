"""LedgerEntry domain entity."""

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal


@dataclass(slots=True)
class LedgerEntry:
    entry_id: int
    user_id: int
    wallet_id: int
    wallet_name: str
    category_id: int
    category_name: str
    polarity: str
    amount: Decimal
    entry_date: date
    note: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
