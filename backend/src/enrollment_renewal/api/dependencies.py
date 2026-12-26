from dataclasses import dataclass
from datetime import date

from enrollment_renewal.adapters.clock import SystemClock
from enrollment_renewal.adapters.fakes.attempt_counter import InMemoryAttemptCounter
from enrollment_renewal.adapters.fakes.clock import FixedClock
from enrollment_renewal.adapters.fakes.demo_data import DEMO_CODE, demo_repository, demo_storage
from enrollment_renewal.adapters.fakes.otp import FakeOtp
from enrollment_renewal.adapters.fakes.slip_storage import InMemorySlipStorage
from enrollment_renewal.adapters.session.jwt_sessions import JwtSessions
from enrollment_renewal.config import Config
from enrollment_renewal.domain.campaign import Campaign
from enrollment_renewal.ports.attempt_counter import AttemptCounter
from enrollment_renewal.ports.clock import Clock
from enrollment_renewal.ports.otp import OtpService
from enrollment_renewal.ports.repository import EnrollmentRepository
from enrollment_renewal.ports.sessions import Sessions
from enrollment_renewal.ports.slip_storage import SlipStorage

TEST_SECRET = "test-secret-with-at-least-32-bytes-here"  # noqa: S105  test-only value

# In this public extract the integration adapters (read warehouse, PDF storage,
# distributed counter and WhatsApp delivery) are not included: they carry a client's
# schema and infrastructure. The ports and fakes are all here, so the API starts and
# the suite runs without any credentials.
#
# The shape of the composition root was kept on purpose: each integration is decided
# by its own environment variable, so they can be switched on one at a time. With the
# variable set, the factory fails saying what is missing instead of pretending the
# adapter exists.
_MISSING = (
    "The concrete adapter for {0} is not part of this public extract. "
    "Leave {1} empty to start with the demo fake."
)


@dataclass(frozen=True, slots=True)
class Dependencies:
    """Composition root: builds the concrete adapters and hands out the ports."""

    repository: EnrollmentRepository
    otp: OtpService
    sessions: Sessions
    storage: SlipStorage
    counter: AttemptCounter
    clock: Clock
    campaign: Campaign
    target_school_year: int
    send_limit: int
    attempt_limit: int
    support_link: str

    @classmethod
    def from_config(cls, config: Config) -> "Dependencies":
        return cls(
            repository=cls._repository(config),
            otp=cls._otp(config),
            storage=cls._storage(config),
            counter=cls._counter(config),
            sessions=JwtSessions(
                secret=config.jwt_secret, expiry_minutes=config.jwt_expiry_minutes
            ),
            clock=SystemClock(),
            campaign=Campaign(discount_valid_until=config.discount_valid_until),
            target_school_year=config.target_school_year,
            send_limit=config.otp_max_sends,
            attempt_limit=config.otp_max_attempts,
            support_link=config.support_whatsapp_link,
        )

    @staticmethod
    def _otp(config: Config) -> OtpService:
        ready = (
            config.twilio_account_sid
            and config.twilio_auth_token
            and config.twilio_whatsapp_number
            and config.twilio_content_sid_otp
            and config.otp_secret
        )
        if not ready:
            return FakeOtp(correct_code=DEMO_CODE)
        raise NotImplementedError(_MISSING.format("WhatsApp OTP delivery", "TWILIO_*"))

    @staticmethod
    def _counter(config: Config) -> AttemptCounter:
        # Without a project this falls back to the in-memory counter, which is only for
        # development: with several production instances it holds nothing back.
        if not config.gcp_project:
            return InMemoryAttemptCounter()
        raise NotImplementedError(_MISSING.format("distributed attempt counting", "GCP_PROJECT"))

    @staticmethod
    def _repository(config: Config) -> EnrollmentRepository:
        if not (config.motherduck_token and config.motherduck_database):
            return demo_repository()
        raise NotImplementedError(
            _MISSING.format("reading the school-management system", "MOTHERDUCK_*")
        )

    @staticmethod
    def _storage(config: Config) -> SlipStorage:
        if not config.gcs_slip_bucket:
            return demo_storage()
        raise NotImplementedError(_MISSING.format("payment slip storage", "GCS_SLIP_BUCKET"))

    @classmethod
    def for_tests(
        cls,
        repository: EnrollmentRepository,
        otp: OtpService,
        storage: SlipStorage | None = None,
        support_link: str = "",
        discount_valid_until: date = date(2027, 1, 31),
        target_school_year: int = 2027,
        today: date = date(2026, 9, 9),
        send_limit: int = 100,
        attempt_limit: int = 100,
    ) -> "Dependencies":
        return cls(
            repository=repository,
            otp=otp,
            sessions=JwtSessions(secret=TEST_SECRET, expiry_minutes=30),
            storage=storage or InMemorySlipStorage(),
            counter=InMemoryAttemptCounter(),
            clock=FixedClock(today),
            campaign=Campaign(discount_valid_until=discount_valid_until),
            target_school_year=target_school_year,
            send_limit=send_limit,
            attempt_limit=attempt_limit,
            support_link=support_link,
        )
