"""Shared validation and period-boundary helpers."""

from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import re

from app.logic.exceptions import DomainValidationError

VALID_POLARITIES = ("Income", "Expense")
VALID_WALLET_TYPES = ("Cash", "Bank", "Card")
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_polarity(raw: str | None) -> str:
    val = (raw or "").strip()
    if val not in VALID_POLARITIES:
        raise DomainValidationError("Type must be Income or Expense.")
    return val


def validate_wallet_type(raw: str | None) -> str:
    val = (raw or "").strip()
    if val not in VALID_WALLET_TYPES:
        raise DomainValidationError("Wallet type must be Cash, Bank, or Card.")
    return val


def validate_email(raw: str | None) -> str:
    email = (raw or "").strip().lower()
    if not email or len(email) > 255 or not _EMAIL_RE.match(email):
        raise DomainValidationError("Please provide a valid email address.")
    return email


def parse_decimal(raw_value, field_name: str = "Amount", allow_zero: bool = False) -> Decimal:
    if raw_value is None or str(raw_value).strip() == "":
        raise DomainValidationError(f"{field_name} is required.")
    try:
        dec = Decimal(str(raw_value).strip())
    except InvalidOperation as exc:
        raise DomainValidationError(f"{field_name} must be a valid number.") from exc

    if not dec.is_finite():
        raise DomainValidationError(f"{field_name} must be a valid number.")
    if allow_zero:
        if dec < Decimal("0"):
            raise DomainValidationError(f"{field_name} cannot be negative.")
    elif dec <= Decimal("0"):
        raise DomainValidationError(f"{field_name} must be greater than zero.")

    if dec.as_tuple().exponent < -2:
        raise DomainValidationError(f"{field_name} cannot exceed 2 decimal places.")

    quantized = dec.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if quantized > Decimal("9999999999.99"):
        raise DomainValidationError(f"{field_name} exceeds the maximum supported limit.")
    return quantized


def parse_iso_date(raw_value: str | date | None, field_name: str = "Date") -> date:
    if isinstance(raw_value, date) and not isinstance(raw_value, datetime):
        return raw_value
    text = (raw_value or "").strip()
    if not text:
        raise DomainValidationError(f"{field_name} is required.")
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError as exc:
        raise DomainValidationError(f"{field_name} must be YYYY-MM-DD.") from exc


def parse_id(raw_value, label: str = "Record") -> int:
    try:
        val = int(str(raw_value).strip())
    except (TypeError, ValueError) as exc:
        raise DomainValidationError(f"Invalid {label} selection.") from exc
    if val <= 0:
        raise DomainValidationError(f"Invalid {label} selection.")
    return val


def parse_period(year_raw, month_raw) -> tuple[int, int]:
    try:
        year = int(str(year_raw).strip())
        month = int(str(month_raw).strip())
    except (TypeError, ValueError) as exc:
        raise DomainValidationError("Year and month must be valid numbers.") from exc
    if year < 2000 or year > 2100:
        raise DomainValidationError("Year must be between 2000 and 2100.")
    if month < 1 or month > 12:
        raise DomainValidationError("Month must be between 1 and 12.")
    return year, month


def month_range(year: int, month: int) -> tuple[date, date]:
    start = date(year, month, 1)
    end_excl = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
    return start, end_excl
