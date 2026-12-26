from decimal import Decimal

import pytest

from enrollment_renewal.adapters.fakes.otp import FakeOtp
from enrollment_renewal.adapters.fakes.repository import InMemoryRepository
from enrollment_renewal.domain.cpf import Cpf
from enrollment_renewal.domain.models import Charge, Guardian, Service, Student
from enrollment_renewal.domain.phone import Phone

GUARDIAN_CPF = "529.982.247-25"
OTHER_GUARDIAN_CPF = "168.995.350-09"
UNKNOWN_CPF = "111.444.777-35"


@pytest.fixture
def guardian() -> Guardian:
    return Guardian(
        ids=("GUARD-1",),
        name="CARLA SOUZA LIMA",
        cpf=Cpf.parse(GUARDIAN_CPF),
        phone=Phone.parse("(11) 98888-7777"),
    )


@pytest.fixture
def student_a() -> Student:
    return Student(
        enrollment_id="100001", name="ANA BEATRIZ SOUZA LIMA", class_group="1.FD1.3A.T01"
    )


@pytest.fixture
def student_b() -> Student:
    return Student(
        enrollment_id="100002", name="PEDRO HENRIQUE SOUZA LIMA", class_group="2.FD2.1A.T03"
    )


@pytest.fixture
def repository(guardian: Guardian, student_a: Student, student_b: Student) -> InMemoryRepository:
    repo = InMemoryRepository()
    repo.add_guardian(guardian, students=[student_a, student_b])

    amounts = [
        (student_a, Service.ENROLLMENT, "1000.00", "800.00"),
        (student_b, Service.ENROLLMENT, "1000.00", "800.00"),
        (student_a, Service.COURSE_MATERIALS, "400.00", "360.00"),
    ]
    for student, service, original, discounted in amounts:
        repo.add_charge(
            "GUARD-1",
            Charge(
                student=student,
                service=service,
                original_amount=Decimal(original),
                discounted_amount=Decimal(discounted),
            ),
        )
    return repo


@pytest.fixture
def otp() -> FakeOtp:
    return FakeOtp(correct_code="123456")
