class AuthError(Exception):
    """Base exception for authentication failures."""


class UserDoesNotExist(AuthError):
    """Raised when no user matches the given credentials."""


class UserAlreadyExists(AuthError):
    """Raised when a user with the given email is already registered."""
