class DomainError(Exception):
    """Base class for every business-rule error."""


class InvalidCpf(DomainError):
    pass


class InvalidPhone(DomainError):
    pass


class GuardianNotFound(DomainError):
    pass


class InvalidCode(DomainError):
    pass


class TooManyAttempts(DomainError):
    """Limit of wrong codes or of code deliveries reached."""


class InvalidSession(DomainError):
    """Token missing, tampered with or expired."""


class StudentNotAuthorized(DomainError):
    """The requested enrollment does not belong to the session's guardian."""


class SlipUnavailable(DomainError):
    pass
