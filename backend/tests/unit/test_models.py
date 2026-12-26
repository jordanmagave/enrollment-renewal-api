from decimal import Decimal

from enrollment_renewal.domain.models import Charge, Service, Student


def student() -> Student:
    return Student(
        enrollment_id="100001", name="ANA BEATRIZ SOUZA LIMA", class_group="1.FD1.3A.T01"
    )


def test_the_discount_is_the_difference_between_full_and_discounted_amounts() -> None:
    charge = Charge(
        student=student(),
        service=Service.ENROLLMENT,
        original_amount=Decimal("1000.00"),
        discounted_amount=Decimal("800.00"),
    )

    assert charge.discount == Decimal("200.00")


def test_a_charge_without_discount_saves_nothing() -> None:
    charge = Charge(
        student=student(),
        service=Service.COURSE_MATERIALS,
        original_amount=Decimal("400.00"),
        discounted_amount=Decimal("400.00"),
    )

    assert charge.discount == Decimal("0.00")
