from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from enrollment_renewal.domain.errors import (
    DomainError,
    GuardianNotFound,
    InvalidCode,
    InvalidCpf,
    InvalidPhone,
    InvalidSession,
    SlipUnavailable,
    StudentNotAuthorized,
    TooManyAttempts,
)

# Each domain error becomes an HTTP status plus a stable code for the front end.
_MAP: dict[type[DomainError], tuple[int, str]] = {
    InvalidCpf: (status.HTTP_400_BAD_REQUEST, "invalid_cpf"),
    InvalidPhone: (status.HTTP_400_BAD_REQUEST, "invalid_phone"),
    GuardianNotFound: (status.HTTP_404_NOT_FOUND, "guardian_not_found"),
    InvalidCode: (status.HTTP_401_UNAUTHORIZED, "invalid_code"),
    TooManyAttempts: (status.HTTP_429_TOO_MANY_REQUESTS, "too_many_attempts"),
    InvalidSession: (status.HTTP_401_UNAUTHORIZED, "invalid_session"),
    StudentNotAuthorized: (status.HTTP_403_FORBIDDEN, "student_not_authorized"),
    SlipUnavailable: (status.HTTP_404_NOT_FOUND, "slip_unavailable"),
}

_DEFAULT = (status.HTTP_400_BAD_REQUEST, "domain_error")


def register_handlers(app: FastAPI, support_link: str) -> None:
    @app.exception_handler(DomainError)
    async def _handle(_: Request, error: Exception) -> JSONResponse:
        http_status, code = (
            _MAP.get(type(error), _DEFAULT) if isinstance(error, DomainError) else _DEFAULT
        )
        return JSONResponse(
            status_code=http_status,
            content={"code": code, "message": str(error), "support_link": support_link},
        )
