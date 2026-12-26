import json
import logging
import time
from collections.abc import Awaitable, Callable
from typing import IO, Any

from fastapi import FastAPI, Request, Response

_LOGGER = "enrollment_renewal"

# Cloud Logging reads "severity"; without it everything lands as text with no level.
_EXTRA_FIELDS = "fields"


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        entry: dict[str, Any] = {
            "severity": record.levelname,
            "message": record.getMessage(),
        }
        entry.update(getattr(record, _EXTRA_FIELDS, {}))

        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)

        return json.dumps(entry, ensure_ascii=False)


def configure_logging(target: IO[str] | None = None) -> logging.Logger:
    handler = logging.StreamHandler(target) if target else logging.StreamHandler()
    handler.setFormatter(JsonFormatter())

    logger = logging.getLogger(_LOGGER)
    logger.handlers = [handler]
    logger.setLevel(logging.INFO)
    logger.propagate = False
    return logger


def _severity(status: int) -> int:
    if status >= 500:
        return logging.ERROR
    if status >= 400:
        return logging.WARNING
    return logging.INFO


def _route(request: Request) -> str:
    """The route template, never the real path: the enrollment ID in a URL identifies a child.

    The template is rebuilt by replacing each path-parameter value with its name. That way
    the router prefix is included (`scope["route"]` in this FastAPI version comes without
    it) and the concrete value is guaranteed to be replaced.
    """
    if request.scope.get("route") is None:
        return "unknown"

    path = request.url.path
    for name, value in (request.scope.get("path_params") or {}).items():
        path = path.replace(str(value), "{" + name + "}")
    return path


def register_logging_middleware(app: FastAPI) -> None:
    logger = logging.getLogger(_LOGGER)

    @app.middleware("http")
    async def _log(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        start = time.perf_counter()
        response = await call_next(request)
        duration = (time.perf_counter() - start) * 1000

        # Never log the body, query string, headers or the concrete path: each of them
        # carries a CPF, a phone number, a token or an enrollment ID.
        logger.log(
            _severity(response.status_code),
            "request",
            extra={
                _EXTRA_FIELDS: {
                    "method": request.method,
                    "route": _route(request),
                    "status": response.status_code,
                    "duration_ms": round(duration, 1),
                }
            },
        )
        return response
