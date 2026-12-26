from dataclasses import dataclass, field

from enrollment_renewal.adapters.otp.derived_code import DerivedCode
from enrollment_renewal.domain.phone import Phone
from enrollment_renewal.ports.messenger import WhatsAppMessenger


@dataclass(frozen=True, slots=True)
class WhatsAppOtpService:
    """Implements OtpService: generates the derived code and delivers it over WhatsApp.

    Resending inside the same window repeats the code, so a message the guardian
    already received stays valid.
    """

    codes: DerivedCode = field(repr=False)
    messenger: WhatsAppMessenger

    def send(self, phone: Phone) -> None:
        self.messenger.send_code(phone, self.codes.generate(phone.e164))

    def verify(self, phone: Phone, code: str) -> bool:
        return self.codes.check(phone.e164, code)
