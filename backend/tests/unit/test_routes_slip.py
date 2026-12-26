import pytest
from fastapi.testclient import TestClient

from enrollment_renewal.adapters.fakes.otp import FakeOtp
from enrollment_renewal.adapters.fakes.repository import InMemoryRepository
from enrollment_renewal.adapters.fakes.slip_storage import InMemorySlipStorage
from enrollment_renewal.api.dependencies import Dependencies
from enrollment_renewal.api.main import create_app
from enrollment_renewal.domain.cpf import Cpf
from enrollment_renewal.domain.models import Guardian, Service, Student
from enrollment_renewal.domain.phone import Phone
from tests.conftest import GUARDIAN_CPF, OTHER_GUARDIAN_CPF


@pytest.fixture
def storage() -> InMemorySlipStorage:
    storage = InMemorySlipStorage()
    for service, content in (
        (Service.ENROLLMENT, b"%PDF-1.4 enrollment"),
        (Service.COURSE_MATERIALS, b"%PDF-1.4 materials"),
    ):
        storage.add(
            service,
            enrollment_id="100001",
            filename="100001-ANA BEATRIZ SOUZA LIMA.pdf",
            content=content,
        )
    return storage


@pytest.fixture
def client(
    repository: InMemoryRepository, otp: FakeOtp, storage: InMemorySlipStorage
) -> TestClient:
    return TestClient(
        create_app(Dependencies.for_tests(repository=repository, otp=otp, storage=storage))
    )


@pytest.fixture
def auth(client: TestClient) -> dict[str, str]:
    response = client.post("/api/v1/auth/verify", json={"cpf": GUARDIAN_CPF, "code": "123456"})
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_downloads_the_enrollment_slip(client: TestClient, auth: dict[str, str]) -> None:
    response = client.get("/api/v1/enrollments/100001/slip", headers=auth)

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content == b"%PDF-1.4 enrollment"


def test_a_filename_with_spaces_goes_into_content_disposition(
    client: TestClient, auth: dict[str, str]
) -> None:
    disposition = client.get("/api/v1/enrollments/100001/slip", headers=auth).headers[
        "content-disposition"
    ]

    assert disposition.startswith("attachment;")
    assert "100001-ANA%20BEATRIZ%20SOUZA%20LIMA.pdf" in disposition


def test_the_course_materials_slip_comes_from_the_other_folder(
    client: TestClient, auth: dict[str, str]
) -> None:
    response = client.get("/api/v1/course-materials/100001/slip", headers=auth)

    assert response.content == b"%PDF-1.4 materials"


def test_a_student_of_another_guardian_gets_403(
    client: TestClient, repository: InMemoryRepository
) -> None:
    """The JWT carries the authorized enrollments; any other one is refused."""
    other = Guardian(
        ids=("GUARD-2",),
        name="JOAO DA SILVA",
        cpf=Cpf.parse(OTHER_GUARDIAN_CPF),
        phone=Phone.parse("(11) 97777-6666"),
    )
    repository.add_guardian(
        other,
        students=[
            Student(enrollment_id="300100", name="PEDRO DA SILVA", class_group="3.FD3.2B.T02")
        ],
    )
    token = client.post(
        "/api/v1/auth/verify", json={"cpf": OTHER_GUARDIAN_CPF, "code": "123456"}
    ).json()["access_token"]

    response = client.get(
        "/api/v1/enrollments/100001/slip", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403
    assert response.json()["code"] == "student_not_authorized"


def test_no_token_no_download(client: TestClient) -> None:
    assert client.get("/api/v1/enrollments/100001/slip").status_code == 401


def test_a_slip_missing_from_the_bucket_answers_404(
    client: TestClient, auth: dict[str, str]
) -> None:
    response = client.get("/api/v1/enrollments/100002/slip", headers=auth)

    assert response.status_code == 404
    assert response.json()["code"] == "slip_unavailable"


def test_the_listing_flags_which_slips_are_ready(client: TestClient, auth: dict[str, str]) -> None:
    items = client.get("/api/v1/enrollments", headers=auth).json()["items"]

    availability = {item["enrollment_id"]: item["slip_available"] for item in items}
    assert availability == {"100001": True, "100002": False}
