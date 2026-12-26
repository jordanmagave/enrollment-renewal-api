"""CPF: the Brazilian individual taxpayer ID, used here as the guardian's login."""

import hashlib
import re
from dataclasses import dataclass
from typing import Self

from enrollment_renewal.domain.errors import InvalidCpf

_NON_DIGIT = re.compile(r"\D")


def _check_digit(digits: str, first_weight: int) -> str:
    total = sum(int(d) * (first_weight - i) for i, d in enumerate(digits))
    remainder = (total * 10) % 11
    return "0" if remainder == 10 else str(remainder)


@dataclass(frozen=True, slots=True, repr=False)
class Cpf:
    digits: str

    @classmethod
    def parse(cls, text: str) -> Self:
        digits = _NON_DIGIT.sub("", text or "")

        if len(digits) != 11 or len(set(digits)) == 1:
            raise InvalidCpf("Invalid CPF")

        if _check_digit(digits[:9], 10) != digits[9]:
            raise InvalidCpf("Invalid CPF")
        if _check_digit(digits[:10], 11) != digits[10]:
            raise InvalidCpf("Invalid CPF")

        return cls(digits)

    def masked(self) -> str:
        return f"***.***.{self.digits[6:9]}-{self.digits[9:]}"

    def hash(self) -> str:
        """Stable identifier for logs and the JWT subject, without exposing the CPF."""
        return hashlib.sha256(self.digits.encode()).hexdigest()

    def __repr__(self) -> str:
        return f"Cpf({self.masked()})"

    def __str__(self) -> str:
        return self.masked()
