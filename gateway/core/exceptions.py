import logging
from fastapi import Request, status, FastAPI
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


class AppException(Exception):
    """Base class for all custom exceptions in the application."""
    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    log_level: int = logging.ERROR
    default_message: str = "An unexpected internal error occurred."

    def __init__(self, message: str | None = None):
        super().__init__(message or self.default_message)
        self.message = message or self.default_message

    def to_response(self) -> JSONResponse:
        """Convert this exception into a FastAPI JSON response."""
        return JSONResponse(
            status_code=self.status_code,
            content={"detail": self.message},
        )

    def log(self):
        """Log the exception based on its severity."""
        logger.log(self.log_level, f"{self.status_code} {self.__class__.__name__}: {self.message}")


# --- Derived Exceptions -------------------------------------------------------

class BadRequestError(AppException):
    status_code = status.HTTP_400_BAD_REQUEST
    log_level = logging.WARNING
    default_message = "Invalid request parameters provided."


class NotFoundError(AppException):
    status_code = status.HTTP_404_NOT_FOUND
    log_level = logging.WARNING
    default_message = "Requested resource was not found."


class ServiceUnavailableError(AppException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    log_level = logging.ERROR
    default_message = "Downstream service unavailable."


# --- Registration -------------------------------------------------------------

def register_exception_handlers(app: FastAPI) -> None:
    """Attach all custom exception handlers dynamically."""

    @app.exception_handler(AppException)
    async def handle_app_exceptions(request: Request, exc: AppException):
        exc.log()
        return exc.to_response()

    @app.exception_handler(Exception)
    async def handle_unexpected_exceptions(request: Request, exc: Exception):
        logger.exception(f"Unhandled exception: {exc}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "An unexpected error occurred."},
        )
