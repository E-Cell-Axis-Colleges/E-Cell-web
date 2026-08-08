"""
E-Cell Backend — FastAPI Application Entry Point.

This module:
- Creates the FastAPI app instance with metadata for Swagger/OpenAPI
- Configures CORS, rate limiting, and global exception handlers
- Includes core API routers (auth, users, events, registrations)
- Provides a lifespan handler for startup/shutdown
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.api import auth, users, events, registrations
from app.core.config import get_settings
from app.middleware.error_handler import register_exception_handlers

settings = get_settings()

# Configure logging
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

# Rate limiter
limiter = Limiter(key_func=get_remote_address, default_limits=[settings.RATE_LIMIT])


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan handler for startup and shutdown events.

    On startup: log that the server is running.
    On shutdown: dispose the database engine to close all connections.
    """
    logger.info(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} starting up")
    yield
    # Shutdown — close the database connection pool
    from app.db.database import engine
    await engine.dispose()
    logger.info("🛑 Application shut down — database connections closed")


def create_app() -> FastAPI:
    """Application factory — creates and configures the FastAPI instance."""

    application = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "Production-ready backend API for the Entrepreneurship Cell (E-Cell) website. "
            "Provides authentication, user management, event management, and registrations."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # ── CORS ─────────────────────────────────────────────────────
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Rate Limiting ────────────────────────────────────────────
    application.state.limiter = limiter
    application.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)  # type: ignore[arg-type]

    # ── Exception Handlers ───────────────────────────────────────
    register_exception_handlers(application)

    # ── API Routers ──────────────────────────────────────────────
    application.include_router(auth.router)
    application.include_router(users.router)
    application.include_router(events.router)
    application.include_router(registrations.router)

    # ── Health Check ─────────────────────────────────────────────
    @application.get(
        "/health",
        tags=["Health"],
        summary="Health check",
        description="Returns the current health status of the API.",
    )
    async def health_check():
        return {
            "status": "healthy",
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION,
        }

    return application


# Create the app instance — used by uvicorn
app = create_app()
