from enrollment_renewal.adapters.otp.derived_code import DerivedCode
from enrollment_renewal.adapters.otp.service import WhatsAppOtpService
from enrollment_renewal.domain.phone import Phone

SECRET = "otp-test-secret-with-at-least-32-bytes"


class RecordingMessenger:
    def __init__(self) -> None:
        self.sent: list[tuple[str, str]] = []

    def send_code(self, phone: Phone, code: str) -> None:
        self.sent.append((phone.e164, code))


def service() -> tuple[WhatsAppOtpService, RecordingMessenger]:
    messenger = RecordingMessenger()
    codes = DerivedCode(secret=SECRET, digits=6, validity_minutes=10)
    return WhatsAppOtpService(codes=codes, messenger=messenger), messenger


def test_the_code_sent_is_the_code_accepted() -> None:
    otp, messenger = service()
    phone = Phone.parse("(11) 98888-7777")

    otp.send(phone)

    [(to, code)] = messenger.sent
    assert to == "+5511988887777"
    assert otp.verify(phone, code) is True


def test_resending_in_the_same_window_repeats_the_code() -> None:
    otp, messenger = service()
    phone = Phone.parse("(11) 98888-7777")

    otp.send(phone)
    otp.send(phone)

    assert messenger.sent[0][1] == messenger.sent[1][1]


def test_the_secret_does_not_leak_through_repr() -> None:
    otp, _ = service()

    assert SECRET not in repr(otp)
