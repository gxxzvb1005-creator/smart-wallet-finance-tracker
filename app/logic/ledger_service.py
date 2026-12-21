"""Ledger entry service validating wallet ownership and category polarity."""

from datetime import date, timedelta

from app.data.category_dao import CategoryDAO
from app.data.ledger_dao import LedgerDAO
from app.data.wallet_dao import WalletDAO
from app.domain.ledger_entry import LedgerEntry
from app.logic.exceptions import DomainValidationError, ResourceNotFoundError
from app.logic.validators import (
    month_range,
    parse_decimal,
    parse_id,
    parse_iso_date,
    parse_period,
    validate_polarity,
)


class LedgerService:
    def __init__(
        self,
        ledger_dao: LedgerDAO | None = None,
        wallet_dao: WalletDAO | None = None,
        category_dao: CategoryDAO | None = None,
    ) -> None:
        self.ledger_dao = ledger_dao or LedgerDAO()
        self.wallet_dao = wallet_dao or WalletDAO()
        self.category_dao = category_dao or CategoryDAO()

    def _validate_entry_inputs(
        self,
        user_id: int,
        wallet_raw,
        category_raw,
        polarity_raw,
        amount_raw,
        date_raw,
        note_raw,
    ):
        polarity = validate_polarity(polarity_raw)
        wallet_id = parse_id(wallet_raw, "Wallet")
        category_id = parse_id(category_raw, "Category")
        amount = parse_decimal(amount_raw, "Amount", allow_zero=False)
        entry_date = parse_iso_date(date_raw, "Entry date")
        note = (note_raw or "").strip() or None
        if note and len(note) > 250:
            raise DomainValidationError("Note cannot exceed 250 characters.")

        wallet = self.wallet_dao.get_by_id_and_user(wallet_id, user_id)
        if wallet is None:
            raise DomainValidationError("Selected wallet was not found.")

        category = self.category_dao.get_by_id_and_user(category_id, user_id)
        if category is None:
            raise DomainValidationError("Selected category was not found.")
        if category.polarity != polarity:
            raise DomainValidationError(
                f"Category '{category.category_name}' is {category.polarity} and cannot be used for {polarity}."
            )

        return wallet_id, category_id, polarity, amount, entry_date, note

    def list_entries(
        self,
        user_id: int,
        polarity_raw: str | None = None,
        wallet_raw: str | None = None,
        category_raw: str | None = None,
        start_raw: str | None = None,
        end_raw: str | None = None,
        year_raw: str | None = None,
        month_raw: str | None = None,
    ) -> list[LedgerEntry]:
        start_date: date | None = None
        end_excl: date | None = None

        if start_raw or end_raw:
            if start_raw:
                start_date = parse_iso_date(start_raw, "Start date")
            if end_raw:
                end_excl = parse_iso_date(end_raw, "End date") + timedelta(days=1)
            if start_date and end_excl and start_date >= end_excl:
                raise DomainValidationError("Start date cannot be after end date.")
        elif year_raw and month_raw:
            y, m = parse_period(year_raw, month_raw)
            start_date, end_excl = month_range(y, m)

        polarity = validate_polarity(polarity_raw) if polarity_raw else None
        wallet_id = parse_id(wallet_raw, "Wallet") if wallet_raw else None
        category_id = parse_id(category_raw, "Category") if category_raw else None

        return self.ledger_dao.list_filtered(
            user_id=user_id,
            start_date=start_date,
            end_date_exclusive=end_excl,
            polarity=polarity,
            wallet_id=wallet_id,
            category_id=category_id,
        )

    def get_entry(self, user_id: int, entry_id: int) -> LedgerEntry:
        entry = self.ledger_dao.get_by_id_and_user(entry_id, user_id)
        if entry is None:
            raise ResourceNotFoundError("Ledger entry not found.")
        return entry

    def create_entry(
        self,
        user_id: int,
        wallet_raw,
        category_raw,
        polarity_raw,
        amount_raw,
        date_raw,
        note_raw=None,
    ) -> LedgerEntry:
        w_id, c_id, pol, amt, dt, note = self._validate_entry_inputs(
            user_id, wallet_raw, category_raw, polarity_raw, amount_raw, date_raw, note_raw
        )
        return self.ledger_dao.create(user_id, w_id, c_id, pol, amt, dt, note)

    def update_entry(
        self,
        user_id: int,
        entry_id: int,
        wallet_raw,
        category_raw,
        polarity_raw,
        amount_raw,
        date_raw,
        note_raw=None,
    ) -> None:
        if self.ledger_dao.get_by_id_and_user(entry_id, user_id) is None:
            raise ResourceNotFoundError("Ledger entry not found.")
        w_id, c_id, pol, amt, dt, note = self._validate_entry_inputs(
            user_id, wallet_raw, category_raw, polarity_raw, amount_raw, date_raw, note_raw
        )
        self.ledger_dao.update(entry_id, user_id, w_id, c_id, pol, amt, dt, note)

    def delete_entry(self, user_id: int, entry_id: int) -> None:
        if self.ledger_dao.get_by_id_and_user(entry_id, user_id) is None:
            raise ResourceNotFoundError("Ledger entry not found.")
        self.ledger_dao.delete(entry_id, user_id)
