import pytest
from pydantic import ValidationError

from enrollment_renewal.api.dependencies import Dependencies
from enrollment_renewal.config import Config

SECRET = "x" * 32


def test_a_short_jwt_secret_refuses_to_start() -> None:
    with pytest.raises(ValidationError):
        Config(jwt_secret="short", _env_file=None)  # type: ignore[call-arg]


def test_cors_origins_accept_a_comma_separated_list(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CORS_ORIGINS", "http://a.test, http://b.test")

    config = Config(jwt_secret=SECRET, _env_file=None)  # type: ignore[call-arg]

    assert config.cors_origins == ["http://a.test", "http://b.test"]


def test_without_credentials_every_port_falls_back_to_a_fake() -> None:
    deps = Dependencies.from_config(Config(jwt_secret=SECRET, _env_file=None))  # type: ignore[call-arg]

    assert type(deps.repository).__name__ == "InMemoryRepository"
    assert type(deps.otp).__name__ == "FakeOtp"


@pytest.mark.parametrize(
    ("field", "value", "names"),
    [
        ("gcp_project", "p", "GCP_PROJECT"),
        ("gcs_slip_bucket", "b", "GCS_SLIP_BUCKET"),
    ],
)
def test_an_enabled_integration_says_what_is_missing(field: str, value: str, names: str) -> None:
    config = Config(jwt_secret=SECRET, _env_file=None, **{field: value})  # type: ignore[call-arg]

    with pytest.raises(NotImplementedError, match=names):
        Dependencies.from_config(config)
