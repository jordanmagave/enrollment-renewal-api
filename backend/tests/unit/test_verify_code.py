import pytest

from enrollment_renewal.adapters.fakes.attempt_counter import InMemoryAttemptCounter
from enrollment_renewal.adapters.fakes.otp import FakeOtp
from enrollment_renewal.adapters.fakes.repository import InMemoryRepository
from enrollment_renewal.adapters.session.jwt_sessions import JwtSessions
from enrollment_renewal.domain.cpf import Cpf
from enrollment_renewal.domain.errors import InvalidCode
from enrollment_renewal.use_cases.verify_code import VerifyCode
from tests.conftest import GUARDIAN_CPF, UNKNOWN_CPF

SECRET = "test-secret-with-at-least-32-bytes-here"


def sessions() -> JwtSessions:
    return JwtSessions(secret=SECRET, expiry_minutes=30)


def use_case(repository: InMemoryRepository, otp: FakeOtp) -> VerifyCode:
    return VerifyCode(
        repository=repository,
        otp=otp,
        sessions=sessions(),
        counter=InMemoryAttemptCounter(),
        attempt_limit=5,
    )


def test_the_right_code_opens_a_session_with_the_guardian_students(
    repository: InMemoryRepository, otp: FakeOtp
) -> None:
    issued = use_case(repository, otp).run(Cpf.parse(GUARDIAN_CPF), "123456")

    session = sessions().validate(issued.token)
    assert session.guardian_ids == ("GUARD-1",)
    assert session.enrollment_ids == ("100001", "100002")
    assert session.cpf_hash == Cpf.parse(GUARDIAN_CPF).hash()


def test_a_wrong_code_does_not_open_a_session(repository: InMemoryRepository, otp: FakeOtp) -> None:
    with pytest.raises(InvalidCode):
        use_case(repository, otp).run(Cpf.parse(GUARDIAN_CPF), "999999")


def test_an_unknown_cpf_answers_like_a_wrong_code(
    repository: InMemoryRepository, otp: FakeOtp
) -> None:
    """No difference between "unknown CPF" and "wrong code": the API must not become an
    oracle of who is a student at the school."""
    with pytest.raises(InvalidCode):
        use_case(repository, otp).run(Cpf.parse(UNKNOWN_CPF), "123456")
