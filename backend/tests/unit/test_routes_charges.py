import pytest
from fastapi.testclient import TestClient

from enrollment_renewal.adapters.fakes.otp import FakeOtp
from enrollment_renewal.adapters.fakes.repository import InMemoryRepository
from enrollment_renewal.api.dependencies import Dependencies
from enrollment_renewal.api.main import create_app
from tests.conftest import GUARDIAN_CPF


@pytest.fixture
def client(repository: InMemoryRepository, otp: FakeOtp) -> TestClient:
    return TestClient(create_app(Dependencies.for_tests(repository=repository, otp=otp)))


@pytest.fixture
def auth(client: TestClient) -> dict[str, str]:
    response = client.post("/api/v1/auth/verify", json={"cpf": GUARDIAN_CPF, "code": "123456"})
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_lists_enrollments_with_amounts_and_campaign_deadline(
    client: TestClient, auth: dict[str, str]
) -> None:
    response = client.get("/api/v1/enrollments", headers=auth)

    body = response.json()
    assert response.status_code == 200
    assert body["school_year"] == 2027
    assert body["discount_valid_until"] == "2027-01-31"
    assert body["total_savings"] == "400.00"
    assert body["items"][0] == {
        "enrollment_id": "100001",
        "student_name": "ANA BEATRIZ SOUZA LIMA",
        "class_group": "1.FD1.3A.T01",
        "original_amount": "1000.00",
        "discount": "200.00",
        "discounted_amount": "800.00",
        "slip_available": False,
    }


def test_lists_course_materials_separately(client: TestClient, auth: dict[str, str]) -> None:
    response = client.get("/api/v1/course-materials", headers=auth)

    assert response.status_code == 200
    assert [item["enrollment_id"] for item in response.json()["items"]] == ["100001"]


@pytest.mark.parametrize("route", ["/api/v1/enrollments", "/api/v1/course-materials"])
def test_no_token_lists_nothing(client: TestClient, route: str) -> None:
    assert client.get(route).status_code == 401


@pytest.mark.parametrize("route", ["/api/v1/enrollments", "/api/v1/course-materials"])
def test_a_tampered_token_is_refused(client: TestClient, route: str) -> None:
    response = client.get(route, headers={"Authorization": "Bearer not.a.token"})

    assert response.status_code == 401
    assert response.json()["code"] == "invalid_session"
