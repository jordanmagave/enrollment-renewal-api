import pytest

from enrollment_renewal.domain.cpf import Cpf
from enrollment_renewal.domain.errors import InvalidCpf

VALID_CPF = "529.982.247-25"


def test_accepts_a_formatted_cpf_and_keeps_only_digits() -> None:
    assert Cpf.parse(VALID_CPF).digits == "52998224725"


def test_accepts_an_unformatted_cpf() -> None:
    assert Cpf.parse("52998224725").digits == "52998224725"


def test_ignores_surrounding_whitespace() -> None:
    assert Cpf.parse("  52998224725  ").digits == "52998224725"


@pytest.mark.parametrize(
    "value",
    [
        "",
        "123",
        "5299822472",  # 10 digits
        "529982247250",  # 12 digits
        "abcdefghijk",
        "529.982.247-26",  # wrong check digit
        "11111111111",  # all digits equal
        "00000000000",
    ],
)
def test_rejects_an_invalid_cpf(value: str) -> None:
    with pytest.raises(InvalidCpf):
        Cpf.parse(value)


def test_masked_hides_the_middle() -> None:
    assert Cpf.parse(VALID_CPF).masked() == "***.***.247-25"


def test_repr_never_shows_the_full_number() -> None:
    cpf = Cpf.parse(VALID_CPF)

    assert "52998224725" not in repr(cpf)
    assert "52998224725" not in str(cpf)
    assert "52998224725" not in f"{[cpf]}"


def test_hash_is_stable_and_does_not_contain_the_cpf() -> None:
    cpf = Cpf.parse(VALID_CPF)

    assert cpf.hash() == Cpf.parse("52998224725").hash()
    assert "52998224725" not in cpf.hash()


def test_hash_differs_between_cpfs() -> None:
    assert Cpf.parse(VALID_CPF).hash() != Cpf.parse("168.995.350-09").hash()
