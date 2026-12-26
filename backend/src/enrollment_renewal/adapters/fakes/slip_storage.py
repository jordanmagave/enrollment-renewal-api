from io import BytesIO

from enrollment_renewal.domain.models import Service
from enrollment_renewal.ports.slip_storage import SlipPdf


class InMemorySlipStorage:
    def __init__(self) -> None:
        self._files: dict[tuple[Service, str], tuple[str, bytes]] = {}

    def add(self, service: Service, enrollment_id: str, filename: str, content: bytes) -> None:
        self._files[(service, enrollment_id)] = (filename, content)

    def open(self, service: Service, enrollment_id: str) -> SlipPdf | None:
        file = self._files.get((service, enrollment_id))
        if file is None:
            return None

        name, content = file
        return SlipPdf(filename=name, content=BytesIO(content))

    def exists(self, service: Service, enrollment_id: str) -> bool:
        return (service, enrollment_id) in self._files
