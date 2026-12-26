from fastapi.testclient import TestClient

from enrollment_renewal.adapters.fakes.otp import FakeOtp
from enrollment_renewal.adapters.fakes.repository import InMemoryRepository
from enrollment_renewal.api.dependencies import Dependencies
from enrollment_renewal.api.main import create_app


def test_health_answers_ok() -> None:
    app = create_app(Dependencies.for_tests(repository=InMemoryRepository(), otp=FakeOtp()))

    response = TestClient(app).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
