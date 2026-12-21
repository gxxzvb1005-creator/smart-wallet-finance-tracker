"""Category management service."""

from app.data.category_dao import CategoryDAO
from app.domain.category import Category
from app.logic.exceptions import DomainValidationError, ResourceNotFoundError
from app.logic.validators import validate_polarity


class CategoryService:
    def __init__(self, category_dao: CategoryDAO | None = None) -> None:
        self.category_dao = category_dao or CategoryDAO()

    @staticmethod
    def _clean_name(raw: str | None) -> str:
        name = (raw or "").strip()
        if len(name) < 2 or len(name) > 50:
            raise DomainValidationError("Category name must be between 2 and 50 characters.")
        return name

    def list_categories(self, user_id: int, polarity: str | None = None) -> list[Category]:
        pol = validate_polarity(polarity) if polarity else None
        return self.category_dao.list_by_user(user_id, pol)

    def create_category(self, user_id: int, raw_name: str | None, raw_polarity: str | None) -> Category:
        name = self._clean_name(raw_name)
        polarity = validate_polarity(raw_polarity)
        if self.category_dao.exists_by_name_and_polarity(user_id, name, polarity):
            raise DomainValidationError(f"A {polarity.lower()} category named '{name}' already exists.")
        return self.category_dao.create(user_id, name, polarity)

    def rename_category(self, user_id: int, category_id: int, raw_name: str | None) -> None:
        existing = self.category_dao.get_by_id_and_user(category_id, user_id)
        if existing is None:
            raise ResourceNotFoundError("Category not found.")
        new_name = self._clean_name(raw_name)
        if self.category_dao.exists_by_name_and_polarity(
            user_id, new_name, existing.polarity, exclude_id=category_id
        ):
            raise DomainValidationError(
                f"A {existing.polarity.lower()} category named '{new_name}' already exists."
            )
        self.category_dao.rename(category_id, user_id, new_name)

    def delete_category(self, user_id: int, category_id: int) -> None:
        existing = self.category_dao.get_by_id_and_user(category_id, user_id)
        if existing is None:
            raise ResourceNotFoundError("Category not found.")
        if self.category_dao.is_referenced(category_id, user_id):
            raise DomainValidationError(
                "Cannot delete this category because ledger entries reference it."
            )
        self.category_dao.delete(category_id, user_id)
