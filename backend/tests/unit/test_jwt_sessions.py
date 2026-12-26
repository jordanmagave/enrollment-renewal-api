from datetime import UTC, datetime, timedelta

import pytest

from enrollment_renewal.adapters.session.jwt_sessions import JwtSessions
from enrollment_renewal.domain.errors import InvalidSession

SECRET = "test-secret-with-at-least-32-bytes-here"


def sessions(expiry_minutes: int = 30) -> JwtSessions:
    return JwtSessions(secret=SECRET, expiry_minutes=expiry_minutes)


def test_issue_and_validate_keep_the_session_data() -> None:
    issued = sessions().issue(
        guardian_ids=("GUARD-1",), cpf_hash="abc123", enrollment_ids=("100001", "100002")
    )

    session = sessions().validate(issued.token)

    assert session.guardian_ids == ("GUARD-1",)
    assert session.cpf_hash == "abc123"
    assert session.enrollment_ids == ("100001", "100002")
    assert issued.expires_in_seconds == 30 * 60


def test_an_expired_token_is_refused() -> None:
    yesterday = datetime.now(UTC) - timedelta(days=1)
    issued = sessions().issue(
        guardian_ids=("GUARD-1",), cpf_hash="abc123", enrollment_ids=(), now=yesterday
    )

    with pytest.raises(InvalidSession):
        sessions().validate(issued.token)


def test_a_token_signed_with_another_secret_is_refused() -> None:
    others = JwtSessions(secret="another-secret-with-at-least-32-bytes", expiry_minutes=30)
    issued = others.issue(guardian_ids=("GUARD-1",), cpf_hash="abc123", enrollment_ids=())

    with pytest.raises(InvalidSession):
        sessions().validate(issued.token)


@pytest.mark.parametrize("token", ["", "not-a-jwt", "a.b.c"])
def test_a_malformed_token_is_refused(token: str) -> None:
    with pytest.raises(InvalidSession):
        sessions().validate(token)
