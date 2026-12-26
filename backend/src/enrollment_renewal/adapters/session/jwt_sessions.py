from datetime import UTC, datetime, timedelta
from typing import Any

import jwt

from enrollment_renewal.domain.errors import InvalidSession
from enrollment_renewal.domain.models import IssuedSession, Session

_ALGORITHM = "HS256"


class JwtSessions:
    def __init__(self, secret: str, expiry_minutes: int) -> None:
        self._secret = secret
        self._expiry_minutes = expiry_minutes

    def issue(
        self,
        guardian_ids: tuple[str, ...],
        cpf_hash: str,
        enrollment_ids: tuple[str, ...],
        now: datetime | None = None,
    ) -> IssuedSession:
        issued_at = now or datetime.now(UTC)
        expires_at = issued_at + timedelta(minutes=self._expiry_minutes)

        payload: dict[str, Any] = {
            "sub": cpf_hash,
            "guardian_ids": list(guardian_ids),
            "enrollments": list(enrollment_ids),
            "iat": int(issued_at.timestamp()),
            "exp": int(expires_at.timestamp()),
        }
        token = jwt.encode(payload, self._secret, algorithm=_ALGORITHM)

        return IssuedSession(token=token, expires_in_seconds=self._expiry_minutes * 60)

    def validate(self, token: str) -> Session:
        try:
            payload = jwt.decode(token, self._secret, algorithms=[_ALGORITHM])
        except jwt.PyJWTError as error:
            raise InvalidSession("Invalid or expired session") from error

        return Session(
            guardian_ids=tuple(payload["guardian_ids"]),
            cpf_hash=str(payload["sub"]),
            enrollment_ids=tuple(payload["enrollments"]),
        )
