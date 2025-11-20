from fastapi import Request, status
from fastapi.responses import JSONResponse
import logging

logger = logging.getLogger(__name__)


class ServiceUnavailableError(Exception):
    """Raised when the downstream gRPC or external service is unavailable."""
    def __init__(self, message: str):
        self.message = message


class NotFoundError(Exception):
    """Raised when a requested resource (city, record) cannot be found."""
    def __init__(self, message: str):
        self.message = message


class BadRequestError(Exception):
    """Raised when invalid parameters or data are provided."""
    def __init__(self, message: str):
        self.message = message


def register_exception_handlers(app):
    """Attach exception handlers to a FastAPI app instance."""

    @app.exception_handler(ServiceUnavailableError)
    async def service_unavailable_handler(request: Request, exc: ServiceUnavailableError):
        logger.error(f"503 Service Unavailable: {exc.message}")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"detail": exc.message},
        )

    @app.exception_handler(NotFoundError)
    async def not_found_handler(request: Request, exc: NotFoundError):
        logger.warning(f"404 Not Found: {exc.message}")
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail": exc.message},
        )

    @app.exception_handler(BadRequestError)
    async def bad_request_handler(request: Request, exc: BadRequestError):
        logger.warning(f"400 Bad Request: {exc.message}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": exc.message},
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception(f"500 Internal Server Error: {exc}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "An unexpected internal error occurred."},
        )
