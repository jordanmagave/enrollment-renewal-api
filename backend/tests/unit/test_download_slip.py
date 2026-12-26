import pytest

from enrollment_renewal.adapters.fakes.slip_storage import InMemorySlipStorage
from enrollment_renewal.domain.errors import SlipUnavailable, StudentNotAuthorized
from enrollment_renewal.domain.models import Service, Session
from enrollment_renewal.use_cases.download_slip import DownloadSlip

SESSION = Session(guardian_ids=("GUARD-1",), cpf_hash="abc", enrollment_ids=("100001", "100002"))


@pytest.fixture
def storage() -> InMemorySlipStorage:
    storage = InMemorySlipStorage()
    storage.add(
        Service.ENROLLMENT,
        enrollment_id="100001",
        filename="100001-ANA BEATRIZ SOUZA LIMA.pdf",
        content=b"%PDF-1.4 slip",
    )
    return storage


def test_returns_the_pdf_of_an_authorized_student(storage: InMemorySlipStorage) -> None:
    slip = DownloadSlip(storage=storage).run(
        SESSION, enrollment_id="100001", service=Service.ENROLLMENT
    )

    assert slip.filename == "100001-ANA BEATRIZ SOUZA LIMA.pdf"
    assert slip.content.read() == b"%PDF-1.4 slip"


def test_refuses_a_student_of_another_guardian(storage: InMemorySlipStorage) -> None:
    with pytest.raises(StudentNotAuthorized):
        DownloadSlip(storage=storage).run(
            SESSION, enrollment_id="999999", service=Service.ENROLLMENT
        )


def test_authorized_student_without_a_file_in_the_bucket(storage: InMemorySlipStorage) -> None:
    with pytest.raises(SlipUnavailable):
        DownloadSlip(storage=storage).run(
            SESSION, enrollment_id="100002", service=Service.ENROLLMENT
        )


def test_the_service_keeps_files_apart(storage: InMemorySlipStorage) -> None:
    """Enrollment and course materials live in different bucket folders."""
    with pytest.raises(SlipUnavailable):
        DownloadSlip(storage=storage).run(
            SESSION, enrollment_id="100001", service=Service.COURSE_MATERIALS
        )
