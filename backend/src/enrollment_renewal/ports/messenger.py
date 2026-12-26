from typing import Protocol

from enrollment_renewal.domain.phone import Phone


class WhatsAppMessenger(Protocol):
    """Delivers the code over WhatsApp. Kept apart from code generation so the OTP
    service can be tested without touching Twilio."""

    def send_code(self, phone: Phone, code: str) -> None: ...
