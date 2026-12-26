from datetime import date
from decimal import Decimal

from enrollment_renewal.adapters.fakes.clock import FixedClock
from enrollment_renewal.adapters.fakes.repository import InMemoryRepository
from enrollment_renewal.domain.campaign import Campaign
from enrollment_renewal.domain.models import Charge, Service, Student
from enrollment_renewal.use_cases.list_charges import ListCharges


def use_case(repository: InMemoryRepository, today: date = date(2026, 9, 9)) -> ListCharges:
    return ListCharges(
        repository=repository,
        campaign=Campaign(discount_valid_until=date(2026, 10, 6)),
        clock=FixedClock(today),
        school_year=2027,
    )


def test_lists_the_guardian_enrollment_charges(repository: InMemoryRepository) -> None:
    summary = use_case(repository).run(("GUARD-1",), Service.ENROLLMENT)

    assert [c.student.enrollment_id for c in summary.charges] == ["100001", "100002"]
    assert summary.total_original == Decimal("2000.00")
    assert summary.total_discounted == Decimal("1600.00")
    assert summary.total_savings == Decimal("400.00")


def test_course_materials_bring_only_that_service(repository: InMemoryRepository) -> None:
    summary = use_case(repository).run(("GUARD-1",), Service.COURSE_MATERIALS)

    assert len(summary.charges) == 1
    assert summary.charges[0].service == Service.COURSE_MATERIALS


def test_reports_the_campaign_deadline_so_the_front_end_can_show_urgency(
    repository: InMemoryRepository,
) -> None:
    summary = use_case(repository, today=date(2026, 9, 9)).run(("GUARD-1",), Service.ENROLLMENT)

    assert summary.discount_valid_until == date(2026, 10, 6)
    assert summary.days_left == 27
    assert summary.discount_active is True


def test_after_the_deadline_the_campaign_shows_as_closed(repository: InMemoryRepository) -> None:
    summary = use_case(repository, today=date(2026, 10, 7)).run(("GUARD-1",), Service.ENROLLMENT)

    assert summary.discount_active is False
    assert summary.days_left == 0


def test_the_deadline_from_the_charges_wins_over_the_configured_fallback(
    student_a: Student,
) -> None:
    repo = InMemoryRepository()
    for deadline in (date(2026, 11, 30), date(2026, 11, 15)):
        repo.add_charge(
            "G",
            Charge(
                student=student_a,
                service=Service.ENROLLMENT,
                original_amount=Decimal("1"),
                discounted_amount=Decimal("1"),
                discount_valid_until=deadline,
            ),
        )

    summary = use_case(repo).run(("G",), Service.ENROLLMENT)

    assert summary.discount_valid_until == date(2026, 11, 15)  # the earliest one


def test_a_guardian_without_charges_gets_an_empty_list_and_zero_totals(
    repository: InMemoryRepository,
) -> None:
    summary = use_case(repository).run(("GUARD-WITHOUT-CHARGES",), Service.ENROLLMENT)

    assert summary.charges == []
    assert summary.total_discounted == Decimal("0")
    assert summary.total_savings == Decimal("0")
