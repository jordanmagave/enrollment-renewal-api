from collections.abc import Callable

from fastapi import Request

from enrollment_renewal.domain.errors import InvalidSession
from enrollment_renewal.domain.models import Session
from enrollment_renewal.ports.sessions import Sessions

_PREFIX = "Bearer "


def create_session_dependency(sessions: Sessions) -> Callable[[Request], Session]:
    """Turns the Authorization header into a Session; refuses any invalid token."""

    def dependency(request: Request) -> Session:
        header = request.headers.get("Authorization", "")
        if not header.startswith(_PREFIX):
            raise InvalidSession("Invalid or expired session")

        return sessions.validate(header.removeprefix(_PREFIX).strip())

    return dependency
