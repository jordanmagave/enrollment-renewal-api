from datetime import date
from decimal import Decimal

from enrollment_renewal.adapters.fakes.repository import InMemoryRepository
from enrollment_renewal.adapters.fakes.slip_storage import InMemorySlipStorage
from enrollment_renewal.domain.cpf import Cpf
from enrollment_renewal.domain.models import Charge, Guardian, Service, Student
from enrollment_renewal.domain.phone import Phone

# Canonical test CPF: valid by checksum, belongs to nobody.
DEMO_CPF = "529.982.247-25"
DEMO_CODE = "123456"

_DEMO_STUDENTS = [
    ("100001", "ANA BEATRIZ SOUZA LIMA", "1.FD1.3A.T01"),
    ("100002", "PEDRO HENRIQUE SOUZA LIMA", "2.FD2.1A.T03"),
]


def demo_repository() -> InMemoryRepository:
    """Synthetic data so a front end can integrate before the warehouse is connected."""
    repository = InMemoryRepository()

    guardian = Guardian(
        ids=("1",),
        name="CARLA SOUZA LIMA",
        cpf=Cpf.parse(DEMO_CPF),
        phone=Phone.parse("(11) 90000-0000"),
    )
    first, second = (Student(enrollment_id=e, name=n, class_group=c) for e, n, c in _DEMO_STUDENTS)
    repository.add_guardian(guardian, students=[first, second])

    amounts = [
        (first, Service.ENROLLMENT, "1000.00", "800.00"),
        (second, Service.ENROLLMENT, "1000.00", "800.00"),
        (first, Service.COURSE_MATERIALS, "400.00", "360.00"),
        (second, Service.COURSE_MATERIALS, "400.00", "360.00"),
    ]
    for student, service, original, discounted in amounts:
        repository.add_charge(
            guardian.ids[0],
            Charge(
                student=student,
                service=service,
                original_amount=Decimal(original),
                discount_valid_until=date(2027, 1, 31),
                discounted_amount=Decimal(discounted),
            ),
        )

    return repository


def demo_storage() -> InMemorySlipStorage:
    """Fake PDFs, named like the real bucket: {enrollment_id}-{STUDENT NAME}.pdf."""
    storage = InMemorySlipStorage()

    for service in (Service.ENROLLMENT, Service.COURSE_MATERIALS):
        for enrollment_id, name, _ in _DEMO_STUDENTS:
            storage.add(
                service,
                enrollment_id=enrollment_id,
                filename=f"{enrollment_id}-{name}.pdf",
                content=f"%PDF-1.4 demo slip {service} {enrollment_id}".encode(),
            )

    return storage
