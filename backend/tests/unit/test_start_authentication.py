import pytest

from enrollment_renewal.adapters.fakes.attempt_counter import InMemoryAttemptCounter
from enrollment_renewal.adapters.fakes.otp import FakeOtp
from enrollment_renewal.adapters.fakes.repository import InMemoryRepository
from enrollment_renewal.domain.cpf import Cpf
from enrollment_renewal.domain.errors import GuardianNotFound
from enrollment_renewal.use_cases.start_authentication import StartAuthentication
from tests.conftest import GUARDIAN_CPF, UNKNOWN_CPF


def use_case(repository: InMemoryRepository, otp: FakeOtp) -> StartAuthentication:
    return StartAuthentication(
        repository=repository, otp=otp, counter=InMemoryAttemptCounter(), send_limit=3
    )


def test_sends_the_code_to_the_registered_phone(
    repository: InMemoryRepository, otp: FakeOtp
) -> None:
    phone = use_case(repository, otp).run(Cpf.parse(GUARDIAN_CPF))

    assert phone.e164 == "+5511988887777"
    assert otp.sends == ["+5511988887777"]


def test_unknown_cpf_does_not_send_a_code(repository: InMemoryRepository, otp: FakeOtp) -> None:
    with pytest.raises(GuardianNotFound):
        use_case(repository, otp).run(Cpf.parse(UNKNOWN_CPF))

    assert otp.sends == []
