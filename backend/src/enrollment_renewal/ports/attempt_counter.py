from typing import Protocol


class AttemptCounter(Protocol):
    """Count shared across instances. It is what stops anyone from sweeping the 10^6
    combinations of the code; the code itself is derived and keeps no state."""

    def register(self, key: str) -> int:
        """Increments and returns the total attempts for the key."""
        ...

    def reset(self, key: str) -> None: ...
