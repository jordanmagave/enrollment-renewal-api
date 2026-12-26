from datetime import datetime
from typing import Protocol

from enrollment_renewal.domain.models import IssuedSession, Session


class Sessions(Protocol):
    def issue(
        self,
        guardian_ids: tuple[str, ...],
        cpf_hash: str,
        enrollment_ids: tuple[str, ...],
        now: datetime | None = None,
    ) -> IssuedSession: ...

    def validate(self, token: str) -> Session:
        """Raises InvalidSession if the token is missing, tampered with or expired."""
        ...
