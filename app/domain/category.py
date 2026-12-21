"""Category domain entity."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class Category:
    category_id: int
    user_id: int
    category_name: str
    polarity: str
    is_in_use: bool = False
    created_at: datetime | None = None
