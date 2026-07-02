"""
FastAPI application factory and lifespan manager.

The application is constructed using the factory pattern:
  - `create_application()` builds and configures the FastAPI instance.
  - The module-level `app` object is used by uvicorn.
  - All initialization (migrations, seed) runs in the `lifespan` context manager.

Startup sequence:
  1. Run Alembic migrations (head) — idempotent, safe to run on every boot.
  2. Run database seeder — idempotent, skips already-present records.
  3. Application begins serving requests.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.exceptions import (
    AppError,
    AuthenticationError,
    BusinessRuleError,
    ConflictError,
    NotFoundError,
    PermissionDeniedError,
)
from app.database.session import SessionLocal, engine
from app.database.base import Base


# ---------------------------------------------------------------------------
# Lifespan: startup / shutdown
# ---------------------------------------------------------------------------


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    """
    Application lifespan context manager.

    Runs Alembic migrations and seeds the database on startup.
    Ensures clean shutdown on exit.
    """
    # Run migrations programmatically
    _run_migrations()

    # Seed initial data
    with SessionLocal() as db:
        from app.database.seed import run_seed
        run_seed(db)
        db.commit()

    yield  # Application is running

    # Shutdown: dispose connection pool
    engine.dispose()


def _run_migrations() -> None:
    """Apply any pending Alembic migrations on startup."""
    from alembic import command
    from alembic.config import Config

    alembic_cfg = Config("alembic.ini")
    command.upgrade(alembic_cfg, "head")


# ---------------------------------------------------------------------------
# Application factory
# ---------------------------------------------------------------------------


def create_application() -> FastAPI:
    """Build and configure the FastAPI application."""

    application = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "Enterprise tariff approval system for logistics companies. "
            "Tariffs belong to contracts and require multi-step approval "
            "before becoming commercially active."
        ),
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
        lifespan=lifespan,
    )

    # -------------------------------------------------------------------
    # CORS
    # -------------------------------------------------------------------

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # -------------------------------------------------------------------
    # Logging middleware
    # -------------------------------------------------------------------

    from app.middleware.logging import RequestLoggingMiddleware
    application.add_middleware(RequestLoggingMiddleware)

    # -------------------------------------------------------------------
    # Exception handlers — map domain exceptions to HTTP responses
    # -------------------------------------------------------------------

    @application.exception_handler(AuthenticationError)
    async def handle_auth_error(request: Request, exc: AuthenticationError) -> JSONResponse:
        return JSONResponse(status_code=401, content={"detail": exc.message})

    @application.exception_handler(PermissionDeniedError)
    async def handle_permission_error(request: Request, exc: PermissionDeniedError) -> JSONResponse:
        return JSONResponse(status_code=403, content={"detail": exc.message})

    @application.exception_handler(NotFoundError)
    async def handle_not_found(request: Request, exc: NotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": exc.message})

    @application.exception_handler(ConflictError)
    async def handle_conflict(request: Request, exc: ConflictError) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": exc.message})

    @application.exception_handler(BusinessRuleError)
    async def handle_business_rule(request: Request, exc: BusinessRuleError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": exc.message})

    @application.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(status_code=500, content={"detail": exc.message})

    # -------------------------------------------------------------------
    # Routers
    # -------------------------------------------------------------------

    from app.routers.auth import router as auth_router
    from app.routers.contracts import router as contracts_router
    from app.routers.dashboard import router as dashboard_router
    from app.routers.tariffs import router as tariffs_router

    application.include_router(auth_router, prefix="/api/v1")
    application.include_router(contracts_router, prefix="/api/v1")
    application.include_router(tariffs_router, prefix="/api/v1")
    application.include_router(dashboard_router, prefix="/api/v1")

    # -------------------------------------------------------------------
    # Health check
    # -------------------------------------------------------------------

    @application.get("/health", tags=["System"])
    async def health_check() -> dict[str, str]:
        return {"status": "ok", "version": settings.APP_VERSION}

    return application


# ---------------------------------------------------------------------------
# Application instance (used by uvicorn: `uvicorn app.main:app`)
# ---------------------------------------------------------------------------

app = create_application()
