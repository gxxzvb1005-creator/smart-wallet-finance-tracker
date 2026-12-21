"""User registration and authentication service."""

from werkzeug.security import check_password_hash, generate_password_hash

from app.data.user_dao import UserDAO
from app.domain.user import User
from app.logic.exceptions import DomainValidationError
from app.logic.validators import validate_email


class AuthService:
    def __init__(self, user_dao: UserDAO | None = None) -> None:
        self.user_dao = user_dao or UserDAO()

    def register(
        self,
        display_name: str | None,
        email: str | None,
        password: str | None,
        confirm_password: str | None,
    ) -> User:
        name = (display_name or "").strip()
        if len(name) < 2 or len(name) > 100:
            raise DomainValidationError("Display name must be between 2 and 100 characters.")

        clean_email = validate_email(email)
        pwd = password or ""
        if len(pwd) < 8:
            raise DomainValidationError("Password must be at least 8 characters.")
        if pwd != (confirm_password or ""):
            raise DomainValidationError("Passwords do not match.")

        if self.user_dao.get_by_email(clean_email) is not None:
            raise DomainValidationError("An account with this email already exists.")

        return self.user_dao.create(name, clean_email, generate_password_hash(pwd))

    def login(self, email: str | None, password: str | None) -> User:
        clean_email = (email or "").strip().lower()
        pwd = password or ""
        if not clean_email or not pwd:
            raise DomainValidationError("Email and password are required.")

        user = self.user_dao.get_by_email(clean_email)
        if user is None or not check_password_hash(user.password_hash, pwd):
            raise DomainValidationError("Invalid email or password.")
        return user
