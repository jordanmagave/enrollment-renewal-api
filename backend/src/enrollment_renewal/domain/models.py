from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import StrEnum

from enrollment_renewal.domain.cpf import Cpf
from enrollment_renewal.domain.phone import Phone


class Service(StrEnum):
    """Steps of the journey. The matching service IDs live in `config`."""

    ENROLLMENT = "enrollment"
    COURSE_MATERIALS = "course_materials"


@dataclass(frozen=True, slots=True)
class Guardian:
    """The same CPF can appear in several guardian records, so `ids` is a tuple."""

    ids: tuple[str, ...]
    name: str
    cpf: Cpf
    phone: Phone


@dataclass(frozen=True, slots=True)
class Student:
    enrollment_id: str
    name: str
    class_group: str


@dataclass(frozen=True, slots=True)
class Session:
    guardian_ids: tuple[str, ...]
    cpf_hash: str
    enrollment_ids: tuple[str, ...]

    def authorizes(self, enrollment_id: str) -> bool:
        return enrollment_id in self.enrollment_ids


@dataclass(frozen=True, slots=True)
class IssuedSession:
    token: str
    expires_in_seconds: int


@dataclass(frozen=True, slots=True)
class Charge:
    student: Student
    service: Service
    original_amount: Decimal
    discounted_amount: Decimal
    due_date: date | None = None
    discount_valid_until: date | None = None

    @property
    def discount(self) -> Decimal:
        return self.original_amount - self.discounted_amount
