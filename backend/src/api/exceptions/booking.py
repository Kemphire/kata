class BookingError(Exception):
    """Base exception for booking domain failures."""


class BookingDoesNotExist(BookingError):
    """Raised when no booking matches the given id."""


class BookingNotOwned(BookingError):
    """Raised when the acting user did not make the booking."""


class InsufficientCapacity(BookingError):
    """Raised when the requested tickets exceed the event's remaining capacity."""


class EventAlreadyStarted(BookingError):
    """Raised when booking or cancelling an event that has already started."""
