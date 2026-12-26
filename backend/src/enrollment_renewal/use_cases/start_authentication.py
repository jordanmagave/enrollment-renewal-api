from dataclasses import dataclass

from enrollment_renewal.domain.cpf import Cpf
from enrollment_renewal.domain.errors import GuardianNotFound, TooManyAttempts
from enrollment_renewal.domain.phone import Phone
from enrollment_renewal.ports.attempt_counter import AttemptCounter
from enrollment_renewal.ports.otp import OtpService
from enrollment_renewal.ports.repository import EnrollmentRepository


@dataclass(frozen=True, slots=True)
class StartAuthentication:
    repository: EnrollmentRepository
    otp: OtpService
    counter: AttemptCounter
    send_limit: int

    def run(self, cpf: Cpf) -> Phone:
        # Count before knowing whether the CPF exists: every WhatsApp message costs
        # money, and without a limit anyone could trigger messages in bulk.
        if self.counter.register(f"send:{cpf.hash()}") > self.send_limit:
            raise TooManyAttempts("Too many attempts. Please wait a few minutes")

        guardian = self.repository.find_guardian_by_cpf(cpf)
        if guardian is None:
            raise GuardianNotFound("We could not find this CPF in our records")

        self.otp.send(guardian.phone)
        return guardian.phone
