from enrollment_renewal.domain.phone import Phone


class FakeOtp:
    """OtpService for tests: accepts a single code and records every send."""

    def __init__(self, correct_code: str = "123456") -> None:
        self.correct_code = correct_code
        self.sends: list[str] = []

    def send(self, phone: Phone) -> None:
        self.sends.append(phone.e164)

    def verify(self, phone: Phone, code: str) -> bool:
        return code == self.correct_code
