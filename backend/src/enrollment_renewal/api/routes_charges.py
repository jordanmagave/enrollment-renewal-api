from collections.abc import Iterator
from typing import IO, Annotated
from urllib.parse import quote

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from enrollment_renewal.api.dependencies import Dependencies
from enrollment_renewal.api.routes_auth import ERROR_RESPONSES
from enrollment_renewal.api.schemas import ChargeItem, ChargeListResponse
from enrollment_renewal.api.security import create_session_dependency
from enrollment_renewal.domain.models import Service, Session
from enrollment_renewal.ports.slip_storage import SlipStorage
from enrollment_renewal.use_cases.download_slip import DownloadSlip
from enrollment_renewal.use_cases.list_charges import ChargeSummary, ListCharges

_CHUNK = 64 * 1024


def _response(summary: ChargeSummary, storage: SlipStorage) -> ChargeListResponse:
    return ChargeListResponse(
        school_year=summary.school_year,
        discount_valid_until=summary.discount_valid_until,
        days_left=summary.days_left,
        discount_active=summary.discount_active,
        total_original=summary.total_original,
        total_discounted=summary.total_discounted,
        total_savings=summary.total_savings,
        items=[
            ChargeItem(
                enrollment_id=charge.student.enrollment_id,
                student_name=charge.student.name,
                class_group=charge.student.class_group,
                original_amount=charge.original_amount,
                discount=charge.discount,
                discounted_amount=charge.discounted_amount,
                slip_available=storage.exists(charge.service, charge.student.enrollment_id),
            )
            for charge in summary.charges
        ],
    )


def _chunks(content: IO[bytes]) -> Iterator[bytes]:
    with content:
        while chunk := content.read(_CHUNK):
            yield chunk


def _pdf(filename: str, content: IO[bytes]) -> StreamingResponse:
    # RFC 5987: the name has spaces and accents (e.g. "100001-ANA BEATRIZ SOUZA LIMA.pdf").
    return StreamingResponse(
        _chunks(content),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(filename)}"},
    )


def create_router(dependencies: Dependencies) -> APIRouter:
    router = APIRouter(tags=["charges"])
    CurrentSession = Annotated[Session, Depends(create_session_dependency(dependencies.sessions))]  # noqa: N806

    list_charges = ListCharges(
        repository=dependencies.repository,
        campaign=dependencies.campaign,
        clock=dependencies.clock,
        school_year=dependencies.target_school_year,
    )
    download = DownloadSlip(storage=dependencies.storage)

    @router.get(
        "/enrollments",
        response_model=ChargeListResponse,
        responses=ERROR_RESPONSES,
        summary="Students and enrollment fees for the target school year",
    )
    def list_enrollments(session: CurrentSession) -> ChargeListResponse:
        summary = list_charges.run(session.guardian_ids, Service.ENROLLMENT)
        return _response(summary, dependencies.storage)

    @router.get(
        "/course-materials",
        response_model=ChargeListResponse,
        responses=ERROR_RESPONSES,
        summary="Students and course-material fees for the target school year",
    )
    def list_materials(session: CurrentSession) -> ChargeListResponse:
        summary = list_charges.run(session.guardian_ids, Service.COURSE_MATERIALS)
        return _response(summary, dependencies.storage)

    @router.get(
        "/enrollments/{enrollment_id}/slip",
        responses=ERROR_RESPONSES,
        response_class=StreamingResponse,
        summary="Downloads the student's enrollment payment slip",
    )
    def enrollment_slip(enrollment_id: str, session: CurrentSession) -> StreamingResponse:
        slip = download.run(session, enrollment_id, Service.ENROLLMENT)
        return _pdf(slip.filename, slip.content)

    @router.get(
        "/course-materials/{enrollment_id}/slip",
        responses=ERROR_RESPONSES,
        response_class=StreamingResponse,
        summary="Downloads the student's course-materials payment slip",
    )
    def materials_slip(enrollment_id: str, session: CurrentSession) -> StreamingResponse:
        slip = download.run(session, enrollment_id, Service.COURSE_MATERIALS)
        return _pdf(slip.filename, slip.content)

    return router
