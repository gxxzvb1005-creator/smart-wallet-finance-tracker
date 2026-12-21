"""Domain exceptions for validation and missing resources."""


class DomainValidationError(Exception):
    """Raised when business rules or input constraints fail."""


class ResourceNotFoundError(Exception):
    """Raised when a requested record is missing or owned by another user."""
