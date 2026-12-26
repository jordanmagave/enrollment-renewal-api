import json
import logging
from io import StringIO

import pytest
from fastapi.testclient import TestClient

from enrollment_renewal.adapters.fakes.otp import FakeOtp
from enrollment_renewal.adapters.fakes.repository import InMemoryRepository
from enrollment_renewal.api.dependencies import Dependencies
from enrollment_renewal.api.log import JsonFormatter, configure_logging
from enrollment_renewal.api.main import create_app
from tests.conftest import GUARDIAN_CPF


@pytest.fixture
def output() -> StringIO:
    stream = StringIO()
    configure_logging(target=stream)
    return stream


@pytest.fixture
def client(repository: InMemoryRepository, otp: FakeOtp) -> TestClient:
    return TestClient(create_app(Dependencies.for_tests(repository=repository, otp=otp)))


def lines(output: StringIO) -> list[dict[str, object]]:
    return [json.loads(line) for line in output.getvalue().splitlines() if line.strip()]


def _token(client: TestClient) -> str:
    response = client.post("/api/v1/auth/verify", json={"cpf": GUARDIAN_CPF, "code": "123456"})
    return str(response.json()["access_token"])


def test_each_request_becomes_one_json_line(client: TestClient, output: StringIO) -> None:
    client.get("/health")

    (entry,) = lines(output)
    assert entry["method"] == "GET"
    assert entry["route"] == "/health"
    assert entry["status"] == 200
    assert isinstance(entry["duration_ms"], int | float)


def test_uses_the_severity_field_cloud_logging_expects(
    client: TestClient, output: StringIO
) -> None:
    client.get("/health")

    assert lines(output)[0]["severity"] == "INFO"


def test_a_client_error_is_logged_as_warning(client: TestClient, output: StringIO) -> None:
    client.post("/api/v1/auth/start", json={"cpf": "123"})

    assert lines(output)[0]["severity"] == "WARNING"


def test_a_cpf_sent_in_the_body_never_reaches_the_log(client: TestClient, output: StringIO) -> None:
    client.post("/api/v1/auth/start", json={"cpf": GUARDIAN_CPF})

    text = output.getvalue()
    assert "52998224725" not in text
    assert GUARDIAN_CPF not in text


def test_the_phone_never_reaches_the_log(client: TestClient, output: StringIO) -> None:
    client.post("/api/v1/auth/verify", json={"cpf": GUARDIAN_CPF, "code": "123456"})

    assert "988887777" not in output.getvalue()


def test_the_session_token_never_reaches_the_log(client: TestClient, output: StringIO) -> None:
    token = _token(client)
    client.get("/api/v1/enrollments", headers={"Authorization": f"Bearer {token}"})

    assert token not in output.getvalue()


def test_the_enrollment_id_in_the_url_does_not_leak(client: TestClient, output: StringIO) -> None:
    """The route is logged as a template without the value: the ID identifies a child."""
    token = _token(client)
    client.get("/api/v1/enrollments/100001/slip", headers={"Authorization": f"Bearer {token}"})

    entry = lines(output)[-1]
    assert entry["route"] == "/api/v1/enrollments/{enrollment_id}/slip"
    assert "100001" not in output.getvalue()


def test_the_formatter_serializes_records_without_breaking() -> None:
    record = logging.LogRecord(
        name="test",
        level=logging.ERROR,
        pathname=__file__,
        lineno=1,
        msg="failed",
        args=(),
        exc_info=None,
    )

    assert json.loads(JsonFormatter().format(record))["severity"] == "ERROR"
