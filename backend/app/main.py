"""FastAPI application entrypoint for Mealy/Moore Machine Studio."""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.codegen import router as codegen_router
from app.api.health import router as health_router
from app.api.machines import router as machines_router
from app.api.tests import router as tests_router


def create_app() -> FastAPI:
    """Create and configure the FastAPI application instance."""
    app = FastAPI(
        title="Mealy/Moore Machine Studio API",
        description=(
            "Backend API for validating, simulating, converting, minimizing, "
            "composing, generating code from, and conformance-testing Mealy and Moore FSMs."
        ),
        version="0.1.0",
    )

    default_origins = "http://localhost:5173,http://127.0.0.1:5173"
    raw_origins = os.getenv("CORS_ORIGINS", default_origins)
    allowed_origins = [origin.strip() for origin in raw_origins.split(",") if origin.strip()]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health_router, prefix="/api")
    app.include_router(machines_router, prefix="/api/machines")
    app.include_router(codegen_router, prefix="/api")
    app.include_router(tests_router, prefix="/api/tests")

    return app


app = create_app()
