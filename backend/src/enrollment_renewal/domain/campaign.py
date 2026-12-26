from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True, slots=True)
class Campaign:
    """Commercial deadline of the early-renewal discount."""

    discount_valid_until: date

    def active(self, today: date) -> bool:
        return today <= self.discount_valid_until

    def days_left(self, today: date) -> int:
        return max(0, (self.discount_valid_until - today).days)
