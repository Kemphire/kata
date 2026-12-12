class EventError(Exception):
    """Base exception for event domain failures."""


class EventDoesNotExist(EventError):
    """Raised when no active event matches the given id."""


class EventNotOwned(EventError):
    """Raised when the acting user does not own the event."""


class DuplicateEventCode(EventError):
    """Raised when an active event with the given event_code already exists."""


class EventConstraintViolation(EventError):
    """Raised when the event violates a database check constraint."""


class EventAlreadyStarted(EventError):
    """Raised when mutating an event that has already started."""
