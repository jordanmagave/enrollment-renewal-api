from datetime import date
from typing import Protocol


class Clock(Protocol):
    """Injected so the campaign countdown is testable."""

    def today(self) -> date: ...
