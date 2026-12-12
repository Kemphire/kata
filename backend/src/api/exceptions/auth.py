class AuthError(Exception):
    """Base exception for authentication failures."""


class UserDoesNotExist(AuthError):
    """Raised when no user matches the given credentials."""


class UserAlreadyExists(AuthError):
    """Raised when a user with the given email is already registered."""


class InvalidToken(AuthError):
    """Raised when a token is malformed, has a bad signature, or misses required claims."""


class TokenExpired(AuthError):
    """Raised when a token's exp claim is in the past."""


class InvalidRefreshToken(AuthError):
    """Raised when a refresh token is unknown to the server, expired, or revoked."""
