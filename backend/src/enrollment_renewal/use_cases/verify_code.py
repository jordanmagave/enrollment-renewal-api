from dataclasses import dataclass

from enrollment_renewal.domain.cpf import Cpf
from enrollment_renewal.domain.errors import InvalidCode, TooManyAttempts
from enrollment_renewal.domain.models import IssuedSession
from enrollment_renewal.ports.attempt_counter import AttemptCounter
from enrollment_renewal.ports.otp import OtpService
from enrollment_renewal.ports.repository import EnrollmentRepository
from enrollment_renewal.ports.sessions import Sessions


@dataclass(frozen=True, slots=True)
class VerifyCode:
    repository: EnrollmentRepository
    otp: OtpService
    sessions: Sessions
    counter: AttemptCounter
    attempt_limit: int

    def run(self, cpf: Cpf, code: str) -> IssuedSession:
        key = f"verify:{cpf.hash()}"

        # Count before checking, and count unknown CPFs too: otherwise CPFs could be
        # probed for free and the six-digit code would fall to brute force.
        if self.counter.register(key) > self.attempt_limit:
            raise TooManyAttempts("Too many attempts. Please contact the school")

        guardian = self.repository.find_guardian_by_cpf(cpf)

        # An unknown CPF answers exactly like a wrong code: the API must not reveal
        # who has a record at the school.
        if guardian is None or not self.otp.verify(guardian.phone, code):
            raise InvalidCode("Invalid or expired code")

        self.counter.reset(key)
        students = self.repository.list_students(guardian.ids)

        return self.sessions.issue(
            guardian_ids=guardian.ids,
            cpf_hash=cpf.hash(),
            enrollment_ids=tuple(s.enrollment_id for s in students),
        )
