import pytest
from fastapi.testclient import TestClient

from enrollment_renewal.adapters.fakes.otp import FakeOtp
from enrollment_renewal.adapters.fakes.repository import InMemoryRepository
from enrollment_renewal.api.dependencies import Dependencies
from enrollment_renewal.api.main import create_app
from tests.conftest import GUARDIAN_CPF, UNKNOWN_CPF

SUPPORT_LINK = "https://wa.me/5511999999999"


@pytest.fixture
def client(repository: InMemoryRepository, otp: FakeOtp) -> TestClient:
    deps = Dependencies.for_tests(repository=repository, otp=otp, support_link=SUPPORT_LINK)
    return TestClient(create_app(deps))


def test_start_returns_the_masked_phone(client: TestClient, otp: FakeOtp) -> None:
    response = client.post("/api/v1/auth/start", json={"cpf": GUARDIAN_CPF})

    assert response.status_code == 200
    assert response.json() == {"masked_phone": "(11) ****-7777"}
    assert otp.sends == ["+5511988887777"]


def test_start_with_an_invalid_cpf_refuses_without_calling_otp(
    client: TestClient, otp: FakeOtp
) -> None:
    response = client.post("/api/v1/auth/start", json={"cpf": "123"})

    assert response.status_code == 400
    assert response.json()["code"] == "invalid_cpf"
    assert otp.sends == []


def test_start_with_an_unknown_cpf_points_to_the_school(client: TestClient) -> None:
    response = client.post("/api/v1/auth/start", json={"cpf": UNKNOWN_CPF})

    body = response.json()
    assert response.status_code == 404
    assert body["code"] == "guardian_not_found"
    assert body["support_link"] == SUPPORT_LINK


def test_start_beyond_the_send_limit_answers_429(
    repository: InMemoryRepository, otp: FakeOtp
) -> None:
    deps = Dependencies.for_tests(repository=repository, otp=otp, send_limit=1)
    client = TestClient(create_app(deps))
    client.post("/api/v1/auth/start", json={"cpf": GUARDIAN_CPF})

    response = client.post("/api/v1/auth/start", json={"cpf": GUARDIAN_CPF})

    assert response.status_code == 429
    assert response.json()["code"] == "too_many_attempts"


def test_verify_with_the_right_code_returns_a_token(client: TestClient) -> None:
    response = client.post("/api/v1/auth/verify", json={"cpf": GUARDIAN_CPF, "code": "123456"})

    body = response.json()
    assert response.status_code == 200
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == 1800
    assert body["access_token"]


def test_verify_with_a_wrong_code_points_to_the_school(client: TestClient) -> None:
    response = client.post("/api/v1/auth/verify", json={"cpf": GUARDIAN_CPF, "code": "999999"})

    body = response.json()
    assert response.status_code == 401
    assert body["code"] == "invalid_code"
    assert body["support_link"] == SUPPORT_LINK


def test_an_error_response_never_returns_the_cpf(client: TestClient) -> None:
    response = client.post("/api/v1/auth/verify", json={"cpf": GUARDIAN_CPF, "code": "999999"})

    assert "52998224725" not in response.text
    assert GUARDIAN_CPF not in response.text
