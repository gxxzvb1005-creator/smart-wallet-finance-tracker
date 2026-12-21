"""Wallet management service."""

from app.data.wallet_dao import WalletDAO
from app.domain.wallet import Wallet
from app.logic.exceptions import DomainValidationError, ResourceNotFoundError
from app.logic.validators import parse_decimal, validate_wallet_type


class WalletService:
    def __init__(self, wallet_dao: WalletDAO | None = None) -> None:
        self.wallet_dao = wallet_dao or WalletDAO()

    @staticmethod
    def _clean_name(raw: str | None) -> str:
        name = (raw or "").strip()
        if len(name) < 2 or len(name) > 50:
            raise DomainValidationError("Wallet name must be between 2 and 50 characters.")
        return name

    def list_wallets(self, user_id: int) -> list[Wallet]:
        return self.wallet_dao.list_with_balances(user_id)

    def create_wallet(
        self,
        user_id: int,
        raw_name: str | None,
        raw_type: str | None,
        raw_opening: str | None,
    ) -> Wallet:
        name = self._clean_name(raw_name)
        wallet_type = validate_wallet_type(raw_type)
        opening = parse_decimal(raw_opening or "0.00", "Opening balance", allow_zero=True)

        if self.wallet_dao.exists_by_name(user_id, name):
            raise DomainValidationError(f"A wallet named '{name}' already exists.")

        return self.wallet_dao.create(user_id, name, wallet_type, opening)

    def update_wallet(
        self,
        user_id: int,
        wallet_id: int,
        raw_name: str | None,
        raw_type: str | None,
        raw_opening: str | None,
    ) -> None:
        existing = self.wallet_dao.get_by_id_and_user(wallet_id, user_id)
        if existing is None:
            raise ResourceNotFoundError("Wallet not found.")

        name = self._clean_name(raw_name)
        wallet_type = validate_wallet_type(raw_type)
        opening = parse_decimal(raw_opening, "Opening balance", allow_zero=True)

        if self.wallet_dao.exists_by_name(user_id, name, exclude_id=wallet_id):
            raise DomainValidationError(f"A wallet named '{name}' already exists.")

        self.wallet_dao.update(wallet_id, user_id, name, wallet_type, opening)

    def delete_wallet(self, user_id: int, wallet_id: int) -> None:
        existing = self.wallet_dao.get_by_id_and_user(wallet_id, user_id)
        if existing is None:
            raise ResourceNotFoundError("Wallet not found.")

        if self.wallet_dao.is_referenced(wallet_id, user_id):
            raise DomainValidationError(
                "Cannot delete this wallet because ledger entries reference it."
            )

        self.wallet_dao.delete(wallet_id, user_id)
