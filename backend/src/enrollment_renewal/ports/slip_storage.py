from dataclasses import dataclass
from typing import IO, Protocol

from enrollment_renewal.domain.models import Service


@dataclass(frozen=True, slots=True)
class SlipPdf:
    filename: str
    content: IO[bytes]


class SlipStorage(Protocol):
    """Folder of already-issued payment slips. Each service lives in its own folder."""

    def open(self, service: Service, enrollment_id: str) -> SlipPdf | None: ...

    def exists(self, service: Service, enrollment_id: str) -> bool: ...
