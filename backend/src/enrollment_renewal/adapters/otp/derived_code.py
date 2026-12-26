import hashlib
import hmac
from datetime import UTC, datetime

_MIN_SECRET = 32


class DerivedCode:
    """One-time code derived by HMAC from the phone number and a time window.

    Nothing is stored: the same code is recomputed at verification, as in TOTP. The
    previous window is also accepted, otherwise whoever receives the message in the
    last seconds of a window would type a code that has already expired.

    Note: this solves generation, not brute force. Six digits are one million
    combinations; the attempt limit (AttemptCounter port) is what stops a sweep.
    """

    def __init__(self, secret: str, digits: int, validity_minutes: int) -> None:
        if len(secret) < _MIN_SECRET:
            raise ValueError(f"OTP secret needs at least {_MIN_SECRET} bytes")

        self._secret = secret.encode()
        self._digits = digits
        self._window_seconds = validity_minutes * 60

    def _window(self, now: datetime) -> int:
        return int(now.timestamp()) // self._window_seconds

    def _for_window(self, phone: str, window: int) -> str:
        signature = hmac.new(self._secret, f"{phone}:{window}".encode(), hashlib.sha256).digest()
        number = int.from_bytes(signature[:8], "big") % (10**self._digits)
        return str(number).zfill(self._digits)

    def generate(self, phone: str, now: datetime | None = None) -> str:
        moment = now or datetime.now(UTC)
        return self._for_window(phone, self._window(moment))

    def check(self, phone: str, code: str, now: datetime | None = None) -> bool:
        if len(code) != self._digits or not code.isdigit():
            return False

        moment = now or datetime.now(UTC)
        window = self._window(moment)

        return any(
            hmac.compare_digest(self._for_window(phone, w), code) for w in (window, window - 1)
        )
