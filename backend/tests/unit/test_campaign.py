from datetime import date

from enrollment_renewal.domain.campaign import Campaign

DEADLINE = date(2026, 10, 6)


def test_counts_the_days_left_until_the_deadline() -> None:
    assert Campaign(discount_valid_until=DEADLINE).days_left(today=date(2026, 9, 9)) == 27


def test_the_last_day_still_counts_as_active() -> None:
    campaign = Campaign(discount_valid_until=DEADLINE)

    assert campaign.days_left(today=DEADLINE) == 0
    assert campaign.active(today=DEADLINE) is True


def test_after_the_deadline_the_discount_expires_and_days_never_go_negative() -> None:
    campaign = Campaign(discount_valid_until=DEADLINE)

    assert campaign.active(today=date(2026, 10, 7)) is False
    assert campaign.days_left(today=date(2026, 10, 20)) == 0
