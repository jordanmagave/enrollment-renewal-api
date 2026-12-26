import re
from dataclasses import dataclass
from typing import Self

from enrollment_renewal.domain.errors import InvalidPhone

_NON_DIGIT = re.compile(r"\D")
_BRAZIL_CODE = "55"


@dataclass(frozen=True, slots=True, repr=False)
class Phone:
    """Brazilian phone number in E.164, ready for Twilio."""

    e164: str

    @classmethod
    def parse(cls, text: str) -> Self:
        digits = _NON_DIGIT.sub("", text or "")

        if digits.startswith(_BRAZIL_CODE) and len(digits) in (12, 13):
            digits = digits[2:]

        # Area code (2) + landline (8) or mobile (9) number.
        if len(digits) not in (10, 11):
            raise InvalidPhone("Invalid phone number")

        return cls(f"+{_BRAZIL_CODE}{digits}")

    @property
    def _national(self) -> str:
        return self.e164.removeprefix(f"+{_BRAZIL_CODE}")

    def masked(self) -> str:
        national = self._national
        return f"({national[:2]}) ****-{national[-4:]}"

    def __repr__(self) -> str:
        return f"Phone({self.masked()})"

    def __str__(self) -> str:
        return self.masked()
