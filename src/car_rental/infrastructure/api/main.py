from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from car_rental.adapters.exceptions import InfrastructureException
from car_rental.domain.exceptions import ApplicationException, NotFoundException

# --- NEW IMPORTS ---
from car_rental.infrastructure.api.routers import rentals
from car_rental.infrastructure.container import AppContainer
from car_rental.infrastructure.logging_config import setup_logging

setup_logging()
logger = structlog.get_logger(__name__)

# --- Create and wire the DI container ---
container = AppContainer()
# Wire the container to the modules that need injection
container.wire(modules=[rentals])


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application startup", version=app.version, title=app.title)
    yield
    logger.info("Application shutdown")


app = FastAPI(
    title="Car Rental Hexagonal API",
    description="A hexagonal architecture implementation for\
          a car rental service in Ecuador.",
    version="0.1.0",
    lifespan=lifespan,
)

# --- Include the new router ---
app.include_router(rentals.router, prefix="/v1/rentals", tags=["Rentals"])


# --- Centralized Exception Handlers ---
@app.exception_handler(NotFoundException)
async def not_found_exception_handler(request: Request, exc: NotFoundException):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND, content={"detail": exc.message}
    )


@app.exception_handler(ApplicationException)
async def application_exception_handler(request: Request, exc: ApplicationException):
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT, content={"detail": exc.message}
    )


@app.exception_handler(InfrastructureException)
async def infrastructure_exception_handler(
    request: Request, exc: InfrastructureException
):
    logger.error("Infrastructure error occurred", exc_info=exc)
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "detail": "A service is temporarily unavailable. Please try again later."
        },
    )


# --- API Endpoints ---
@app.get("/", tags=["Root"])
async def get_app_description():
    return {
        "message": "Welcome to the Car Rental API for Ecuador!",
        "title": app.title,
        "version": app.version,
        "documentation": "/docs",
    }


@app.get("/health", status_code=status.HTTP_200_OK, tags=["Health"])
async def health_check():
    return {"status": "ok"}
