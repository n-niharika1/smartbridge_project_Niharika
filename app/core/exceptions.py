"""Domain-specific exceptions and their FastAPI exception handlers."""
from __future__ import annotations

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.core.logging import get_logger

logger = get_logger(__name__)


class AppException(Exception):
    """Base class for all application-level (expected) errors.

    Attributes:
        status_code: HTTP status to return to the client.
        detail: Human-readable message safe to expose to the client.
    """

    status_code: int = status.HTTP_400_BAD_REQUEST
    detail: str = "An application error occurred."

    def __init__(self, detail: str | None = None, status_code: int | None = None) -> None:
        if detail is not None:
            self.detail = detail
        if status_code is not None:
            self.status_code = status_code
        super().__init__(self.detail)


class NotFoundError(AppException):
    """Raised when a requested resource does not exist."""

    status_code = status.HTTP_404_NOT_FOUND
    detail = "Resource not found."


class AlreadyExistsError(AppException):
    """Raised when creating a resource that violates a uniqueness constraint."""

    status_code = status.HTTP_409_CONFLICT
    detail = "Resource already exists."


class AuthenticationError(AppException):
    """Raised on failed authentication (bad credentials / invalid token)."""

    status_code = status.HTTP_401_UNAUTHORIZED
    detail = "Could not validate credentials."


class AuthorizationError(AppException):
    """Raised when an authenticated user lacks permission for an action."""

    status_code = status.HTTP_403_FORBIDDEN
    detail = "Operation not permitted."


class ValidationError(AppException):
    """Raised on business-rule validation failures."""

    status_code = 422  # Unprocessable Content (literal for cross-version stability)
    detail = "Validation failed."


def register_exception_handlers(app: FastAPI) -> None:
    """Attach handlers so domain exceptions become consistent JSON responses."""

    @app.exception_handler(AppException)
    async def _handle_app_exception(_: Request, exc: AppException) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    @app.exception_handler(Exception)
    async def _handle_unexpected(_: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled exception: %s", exc)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Internal server error."},
        )
