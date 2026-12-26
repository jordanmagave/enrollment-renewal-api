"""The code is derived and stateless. What stops a sweep of one million combinations is
the attempt counter, which is why it has its own test file."""

import pytest

from enrollment_renewal.adapters.fakes.attempt_counter import InMemoryAttemptCounter
from enrollment_renewal.adapters.fakes.otp import FakeOtp
from enrollment_renewal.adapters.fakes.repository import InMemoryRepository
from enrollment_renewal.adapters.session.jwt_sessions import JwtSessions
from enrollment_renewal.domain.cpf import Cpf
from enrollment_renewal.domain.errors import InvalidCode, TooManyAttempts
from enrollment_renewal.use_cases.start_authentication import StartAuthentication
from enrollment_renewal.use_cases.verify_code import VerifyCode
from tests.conftest import GUARDIAN_CPF, UNKNOWN_CPF

SECRET = "test-secret-with-at-least-32-bytes-here"


@pytest.fixture
def counter() -> InMemoryAttemptCounter:
    return InMemoryAttemptCounter()


def start(
    repository: InMemoryRepository, otp: FakeOtp, counter: InMemoryAttemptCounter, limit: int = 3
) -> StartAuthentication:
    return StartAuthentication(repository=repository, otp=otp, counter=counter, send_limit=limit)


def verify(
    repository: InMemoryRepository, otp: FakeOtp, counter: InMemoryAttemptCounter, limit: int = 5
) -> VerifyCode:
    return VerifyCode(
        repository=repository,
        otp=otp,
        sessions=JwtSessions(secret=SECRET, expiry_minutes=30),
        counter=counter,
        attempt_limit=limit,
    )


def test_stops_sending_messages_after_the_limit(
    repository: InMemoryRepository, otp: FakeOtp, counter: InMemoryAttemptCounter
) -> None:
    """Every WhatsApp message costs money; without a limit it is an open tap."""
    use_case = start(repository, otp, counter, limit=3)
    for _ in range(3):
        use_case.run(Cpf.parse(GUARDIAN_CPF))

    with pytest.raises(TooManyAttempts):
        use_case.run(Cpf.parse(GUARDIAN_CPF))

    assert len(otp.sends) == 3


def test_blocks_after_the_limit_of_wrong_codes(
    repository: InMemoryRepository, otp: FakeOtp, counter: InMemoryAttemptCounter
) -> None:
    use_case = verify(repository, otp, counter, limit=5)
    for _ in range(5):
        with pytest.raises(InvalidCode):
            use_case.run(Cpf.parse(GUARDIAN_CPF), "999999")

    with pytest.raises(TooManyAttempts):
        use_case.run(Cpf.parse(GUARDIAN_CPF), "999999")


def test_the_block_holds_even_with_the_right_code(
    repository: InMemoryRepository, otp: FakeOtp, counter: InMemoryAttemptCounter
) -> None:
    """Otherwise it would be enough to keep guessing until it works."""
    use_case = verify(repository, otp, counter, limit=2)
    for _ in range(2):
        with pytest.raises(InvalidCode):
            use_case.run(Cpf.parse(GUARDIAN_CPF), "999999")

    with pytest.raises(TooManyAttempts):
        use_case.run(Cpf.parse(GUARDIAN_CPF), "123456")


def test_a_success_resets_the_counter(
    repository: InMemoryRepository, otp: FakeOtp, counter: InMemoryAttemptCounter
) -> None:
    use_case = verify(repository, otp, counter, limit=3)
    with pytest.raises(InvalidCode):
        use_case.run(Cpf.parse(GUARDIAN_CPF), "999999")

    use_case.run(Cpf.parse(GUARDIAN_CPF), "123456")

    for _ in range(3):
        with pytest.raises(InvalidCode):
            use_case.run(Cpf.parse(GUARDIAN_CPF), "999999")


def test_an_unknown_cpf_also_consumes_an_attempt(
    repository: InMemoryRepository, otp: FakeOtp, counter: InMemoryAttemptCounter
) -> None:
    """Without this, CPFs could be probed without spending any attempt."""
    use_case = verify(repository, otp, counter, limit=2)
    for _ in range(2):
        with pytest.raises(InvalidCode):
            use_case.run(Cpf.parse(UNKNOWN_CPF), "123456")

    with pytest.raises(TooManyAttempts):
        use_case.run(Cpf.parse(UNKNOWN_CPF), "123456")


def test_blocking_one_cpf_does_not_affect_another(
    repository: InMemoryRepository, otp: FakeOtp, counter: InMemoryAttemptCounter
) -> None:
    use_case = verify(repository, otp, counter, limit=1)
    with pytest.raises(InvalidCode):
        use_case.run(Cpf.parse(UNKNOWN_CPF), "999999")

    use_case.run(Cpf.parse(GUARDIAN_CPF), "123456")


def test_the_counter_never_stores_the_cpf_in_clear(
    repository: InMemoryRepository, otp: FakeOtp, counter: InMemoryAttemptCounter
) -> None:
    verify(repository, otp, counter).run(Cpf.parse(GUARDIAN_CPF), "123456")

    assert all("52998224725" not in key for key in counter.stored_keys())
