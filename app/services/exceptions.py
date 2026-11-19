class BusinessRuleError(Exception):
    """Base exception for event management business rule violations."""
    pass


class DuplicateRegistrationError(BusinessRuleError):
    """Raised when an attendee attempts to register twice for the same event."""
    pass


class EventFullError(BusinessRuleError):
    """Raised when registration is attempted on an event that reached maximum capacity."""
    pass


class AlreadyCancelledError(BusinessRuleError):
    """Raised when attempting to cancel a registration that has already been cancelled."""
    pass


class CapacityReductionError(BusinessRuleError):
    """Raised when trying to reduce event capacity below the count of active registrations."""
    pass


class EventNotFoundError(BusinessRuleError):
    """Raised when an event cannot be found or is inactive."""
    pass


class RegistrationNotFoundError(BusinessRuleError):
    """Raised when a registration record cannot be found."""
    pass
