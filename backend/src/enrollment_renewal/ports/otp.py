from typing import Protocol

from enrollment_renewal.domain.phone import Phone


class OtpService(Protocol):
    """Sends and checks the one-time verification code."""

    def send(self, phone: Phone) -> None: ...

    def verify(self, phone: Phone, code: str) -> bool: ...
