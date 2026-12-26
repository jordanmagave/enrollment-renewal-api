from collections import defaultdict

from enrollment_renewal.domain.cpf import Cpf
from enrollment_renewal.domain.models import Charge, Guardian, Service, Student


class InMemoryRepository:
    """EnrollmentRepository for tests and credential-free development."""

    def __init__(self) -> None:
        self._guardians: dict[str, Guardian] = {}
        self._students: dict[str, list[Student]] = defaultdict(list)
        self._charges: dict[str, list[Charge]] = defaultdict(list)

    def add_guardian(self, guardian: Guardian, students: list[Student]) -> None:
        self._guardians[guardian.cpf.digits] = guardian
        for guardian_id in guardian.ids:
            self._students[guardian_id] = list(students)

    def add_charge(self, guardian_id: str, charge: Charge) -> None:
        self._charges[guardian_id].append(charge)

    def find_guardian_by_cpf(self, cpf: Cpf) -> Guardian | None:
        return self._guardians.get(cpf.digits)

    def list_students(self, guardian_ids: tuple[str, ...]) -> list[Student]:
        seen: dict[str, Student] = {}
        for guardian_id in guardian_ids:
            for student in self._students[guardian_id]:
                seen.setdefault(student.enrollment_id, student)
        return list(seen.values())

    def list_charges(self, guardian_ids: tuple[str, ...], service: Service) -> list[Charge]:
        return [
            charge
            for guardian_id in guardian_ids
            for charge in self._charges[guardian_id]
            if charge.service == service
        ]
