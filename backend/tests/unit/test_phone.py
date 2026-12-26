import pytest

from enrollment_renewal.domain.errors import InvalidPhone
from enrollment_renewal.domain.phone import Phone


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("(11) 98888-7777", "+5511988887777"),
        ("11988887777", "+5511988887777"),
        ("5511988887777", "+5511988887777"),
        ("+55 11 98888-7777", "+5511988887777"),
        ("11 3222-1111", "+551132221111"),  # landline, 8 digits
    ],
)
def test_normalizes_to_brazilian_e164(value: str, expected: str) -> None:
    assert Phone.parse(value).e164 == expected


@pytest.mark.parametrize("value", ["", "123", "988887777", "abcdefghijk"])
def test_rejects_an_invalid_phone(value: str) -> None:
    with pytest.raises(InvalidPhone):
        Phone.parse(value)


def test_masked_shows_area_code_and_last_four_digits() -> None:
    assert Phone.parse("(11) 98888-7777").masked() == "(11) ****-7777"


def test_repr_never_shows_the_full_number() -> None:
    assert "988887777" not in repr(Phone.parse("(11) 98888-7777"))
