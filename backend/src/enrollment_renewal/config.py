from datetime import date
from functools import lru_cache
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Config(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "local"

    # A short key weakens HS256; RFC 7518 asks for at least 32 bytes.
    jwt_secret: str = Field(min_length=32)
    jwt_expiry_minutes: int = 30
    # NoDecode: without it pydantic-settings tries json.loads on the env value and
    # breaks on a comma-separated list.
    cors_origins: Annotated[list[str], NoDecode] = Field(default_factory=list)

    target_school_year: int = 2027
    discount_valid_until: date = date(2027, 1, 31)
    support_whatsapp_link: str = ""

    motherduck_token: str = ""
    motherduck_database: str = ""

    # Service IDs in the school-management system. Filter by ID, never by name: there
    # are inactive services with the same name that still show up on old charges.
    enrollment_service_ids: list[int] = Field(default_factory=lambda: [1001, 1002])
    materials_service_ids: list[int] = Field(default_factory=lambda: [2001])

    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_whatsapp_number: str = ""
    # Meta-approved Content Template with a single variable: the code.
    twilio_content_sid_otp: str = ""

    # OTP secret, separate from the JWT secret so leaking one does not compromise the other.
    otp_secret: str = ""
    otp_digits: int = 6
    otp_validity_minutes: int = 10
    otp_max_attempts: int = 5
    otp_max_sends: int = 3
    firestore_attempts_collection: str = "otp_attempts"

    # Without an explicit project, storage.Client() probes the GCE metadata server and
    # takes about 25 s to start outside GCP.
    gcp_project: str = ""
    gcs_slip_bucket: str = ""
    gcs_enrollment_prefix: str = ""
    gcs_materials_prefix: str = ""

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _accept_comma_separated_list(cls, value: object) -> object:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value


@lru_cache
def get_config() -> Config:
    return Config()  # type: ignore[call-arg]  # fields come from the environment / .env
