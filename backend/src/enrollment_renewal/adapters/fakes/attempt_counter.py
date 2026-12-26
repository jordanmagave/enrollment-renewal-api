from collections import defaultdict


class InMemoryAttemptCounter:
    """Counter for tests and local development.

    Not fit for production with more than one instance: each process would keep its
    own count, and an attacker would only need to land on another instance.
    """

    def __init__(self) -> None:
        self._counts: dict[str, int] = defaultdict(int)

    def register(self, key: str) -> int:
        self._counts[key] += 1
        return self._counts[key]

    def reset(self, key: str) -> None:
        self._counts.pop(key, None)

    def stored_keys(self) -> list[str]:
        return list(self._counts)
