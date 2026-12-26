from fastapi import APIRouter

from enrollment_renewal.api.dependencies import Dependencies
from enrollment_renewal.api.schemas import (
    ErrorResponse,
    StartAuthenticationRequest,
    StartAuthenticationResponse,
    VerifyCodeRequest,
    VerifyCodeResponse,
)
from enrollment_renewal.domain.cpf import Cpf
from enrollment_renewal.use_cases.start_authentication import StartAuthentication
from enrollment_renewal.use_cases.verify_code import VerifyCode

ERROR_RESPONSES: dict[int | str, dict[str, object]] = {
    400: {"model": ErrorResponse},
    401: {"model": ErrorResponse},
    403: {"model": ErrorResponse},
    404: {"model": ErrorResponse},
    429: {"model": ErrorResponse},
}


def create_router(dependencies: Dependencies) -> APIRouter:
    router = APIRouter(prefix="/auth", tags=["authentication"])

    @router.post(
        "/start",
        response_model=StartAuthenticationResponse,
        responses=ERROR_RESPONSES,
        summary="Sends the verification code to the guardian's WhatsApp",
    )
    def start(request: StartAuthenticationRequest) -> StartAuthenticationResponse:
        use_case = StartAuthentication(
            repository=dependencies.repository,
            otp=dependencies.otp,
            counter=dependencies.counter,
            send_limit=dependencies.send_limit,
        )
        phone = use_case.run(Cpf.parse(request.cpf))
        return StartAuthenticationResponse(masked_phone=phone.masked())

    @router.post(
        "/verify",
        response_model=VerifyCodeResponse,
        responses=ERROR_RESPONSES,
        summary="Checks the code and opens the guardian's session",
    )
    def verify(request: VerifyCodeRequest) -> VerifyCodeResponse:
        use_case = VerifyCode(
            repository=dependencies.repository,
            otp=dependencies.otp,
            sessions=dependencies.sessions,
            counter=dependencies.counter,
            attempt_limit=dependencies.attempt_limit,
        )
        issued = use_case.run(Cpf.parse(request.cpf), request.code)
        return VerifyCodeResponse(access_token=issued.token, expires_in=issued.expires_in_seconds)

    return router
