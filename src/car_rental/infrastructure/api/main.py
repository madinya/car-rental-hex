from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from car_rental.adapters.exceptions import InfrastructureException
from car_rental.domain.exceptions import ApplicationException, NotFoundException
from car_rental.infrastructure.logging_config import setup_logging

setup_logging()

logger = structlog.get_logger(__name__)

app = FastAPI(
    title="Car Rental Hexagonal API",
    description="A hexagonal architecture implementation for a car rental service.",
    version="0.1.0",
)


@app.exception_handler(NotFoundException)
async def not_found_exception_handler(request: Request, exc: NotFoundException):
    """
    Handles exceptions for entities that are not found (e.g., CarNotFound).
    Returns a 404 Not Found response.
    """
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": exc.message},
    )


@app.exception_handler(ApplicationException)
async def application_exception_handler(request: Request, exc: ApplicationException):
    """
    Handles general application/business logic errors (e.g., CarAlreadyRented).
    Returns a 409 Conflict response.
    """
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": exc.message},
    )


@app.exception_handler(InfrastructureException)
async def infrastructure_exception_handler(
    request: Request, exc: InfrastructureException
):
    """
    Handles exceptions related to infrastructure failures (e.g., database connection).
    Returns a 503 Service Unavailable response.
    """
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "detail": "A service is temporarily unavailable. Please try again later."
        },
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manages application startup and shutdown events.
    """
    logger.info("Application startup", version=app.version, title=app.title)
    yield
    logger.info("Application shutdown")


@app.get("/", tags=["Root"])
async def get_app_description():
    """
    Retrieves the basic description and version of the application.
    """
    return {
        "message": "Welcome to the Car Rental API for Ecuador!",
        "title": app.title,
        "version": app.version,
        "documentation": "/docs",
    }


@app.get("/health", status_code=status.HTTP_200_OK, tags=["Health"])
async def health_check():
    """
    Health check endpoint to verify that the service is running.
    """
    return {"status": "ok"}
