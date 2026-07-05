"""FinRelief AI — FastAPI application factory and entrypoint.

Wires together configuration, CORS, database table creation, domain exception
handlers and all feature routers. Run with::

    uvicorn app.main:app --reload --port 8000
"""
from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Importing the models package registers every ORM model on Base.metadata so
# create_all() below creates all tables.
import app.models  # noqa: F401
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.database.base import Base
from app.database.session import engine
from app.routers import all_routers

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Create database tables on startup (idempotent)."""
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully.")
    yield


def create_app() -> FastAPI:
    """Build and configure the FastAPI application instance."""
    configure_logging()

    app = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.API_VERSION,
        description="AI-Powered Debt Relief & Financial Recovery Platform.",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.BACKEND_CORS_ORIGINS,
        allow_origin_regex=settings.CORS_ORIGIN_REGEX or None,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)

    for router in all_routers:
        app.include_router(router)

    logger.info("%s v%s initialised.", settings.PROJECT_NAME, settings.API_VERSION)
    return app


app = create_app()
