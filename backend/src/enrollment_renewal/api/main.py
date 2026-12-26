from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from enrollment_renewal.api import routes_auth, routes_charges
from enrollment_renewal.api.dependencies import Dependencies
from enrollment_renewal.api.errors import register_handlers
from enrollment_renewal.api.log import configure_logging, register_logging_middleware
from enrollment_renewal.config import Config, get_config

API_PREFIX = "/api/v1"


def create_app(dependencies: Dependencies, config: Config | None = None) -> FastAPI:
    app = FastAPI(title="Enrollment Renewal API", version="1.0.0", docs_url="/docs")

    if config and config.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=config.cors_origins,
            allow_methods=["GET", "POST"],
            allow_headers=["Authorization", "Content-Type"],
        )

    register_logging_middleware(app)
    register_handlers(app, support_link=dependencies.support_link)
    app.include_router(routes_auth.create_router(dependencies), prefix=API_PREFIX)
    app.include_router(routes_charges.create_router(dependencies), prefix=API_PREFIX)

    @app.get("/health", tags=["infra"])
    def health() -> dict[str, Any]:
        return {"status": "ok"}

    return app


def build_app() -> FastAPI:
    configure_logging()
    config = get_config()
    return create_app(Dependencies.from_config(config), config)
