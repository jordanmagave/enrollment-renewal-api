from typing import Protocol

from enrollment_renewal.domain.cpf import Cpf
from enrollment_renewal.domain.models import Charge, Guardian, Service, Student


class EnrollmentRepository(Protocol):
    """Read-only access to the mirror of the school-management system."""

    def find_guardian_by_cpf(self, cpf: Cpf) -> Guardian | None:
        """Also None when the guardian exists but has no usable mobile number: without a
        phone the code cannot be sent, and the answer to the client is the same."""
        ...

    def list_students(self, guardian_ids: tuple[str, ...]) -> list[Student]: ...

    def list_charges(self, guardian_ids: tuple[str, ...], service: Service) -> list[Charge]:
        """Only open charges of the target school year."""
        ...
