from dataclasses import dataclass

from enrollment_renewal.domain.errors import SlipUnavailable, StudentNotAuthorized
from enrollment_renewal.domain.models import Service, Session
from enrollment_renewal.ports.slip_storage import SlipPdf, SlipStorage


@dataclass(frozen=True, slots=True)
class DownloadSlip:
    storage: SlipStorage

    def run(self, session: Session, enrollment_id: str, service: Service) -> SlipPdf:
        if not session.authorizes(enrollment_id):
            raise StudentNotAuthorized("This student is not linked to your CPF")

        slip = self.storage.open(service, enrollment_id)
        if slip is None:
            raise SlipUnavailable("Payment slip not available yet")

        return slip
