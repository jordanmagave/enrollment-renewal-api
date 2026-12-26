from datetime import UTC, datetime, timedelta

import pytest

from enrollment_renewal.adapters.otp.derived_code import DerivedCode

SECRET = "otp-test-secret-with-at-least-32-bytes"
NOW = datetime(2026, 9, 10, 14, 30, tzinfo=UTC)
PHONE = "+5511988887777"
OTHER = "+5511977776666"


def generator(digits: int = 6, validity: int = 10) -> DerivedCode:
    return DerivedCode(secret=SECRET, digits=digits, validity_minutes=validity)


def test_same_phone_and_window_give_the_same_code() -> None:
    """The code is stored nowhere: it is recomputed at verification."""
    code = generator().generate(PHONE, now=NOW)

    assert generator().generate(PHONE, now=NOW + timedelta(seconds=30)) == code


def test_different_phones_give_different_codes() -> None:
    assert generator().generate(PHONE, now=NOW) != generator().generate(OTHER, now=NOW)


def test_code_has_the_requested_length_and_only_digits() -> None:
    code = generator(digits=6).generate(PHONE, now=NOW)

    assert len(code) == 6
    assert code.isdigit()


def test_a_different_secret_changes_the_code() -> None:
    other = DerivedCode(
        secret="another-secret-with-at-least-32-bytes", digits=6, validity_minutes=10
    )

    assert other.generate(PHONE, now=NOW) != generator().generate(PHONE, now=NOW)


def test_accepts_the_code_of_the_current_window() -> None:
    code = generator().generate(PHONE, now=NOW)

    assert generator().check(PHONE, code, now=NOW) is True


def test_accepts_the_code_of_the_previous_window() -> None:
    """Without this tolerance, whoever gets the code at the end of a window types it in vain."""
    code = generator().generate(PHONE, now=NOW - timedelta(minutes=10))

    assert generator().check(PHONE, code, now=NOW) is True


def test_refuses_a_code_from_two_windows_ago() -> None:
    old = generator().generate(PHONE, now=NOW - timedelta(minutes=25))

    assert generator().check(PHONE, old, now=NOW) is False


def test_refuses_a_code_for_another_phone() -> None:
    code = generator().generate(OTHER, now=NOW)

    assert generator().check(PHONE, code, now=NOW) is False


@pytest.mark.parametrize("code", ["", "12345", "1234567", "abcdef", "  ", "12 34 56"])
def test_refuses_malformed_input(code: str) -> None:
    assert generator().check(PHONE, code, now=NOW) is False


def test_short_secret_is_refused_at_construction() -> None:
    with pytest.raises(ValueError, match="32"):
        DerivedCode(secret="short", digits=6, validity_minutes=10)
