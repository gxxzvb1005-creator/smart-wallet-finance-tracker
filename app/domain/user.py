"""User domain entity."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class User:
    user_id: int
    display_name: str
    email: str
    password_hash: str
    created_at: datetime | None = None
