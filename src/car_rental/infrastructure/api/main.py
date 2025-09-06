from fastapi import FastAPI, status

# Create the FastAPI application instance
app = FastAPI(
    title="Car Rental Hexagonal API",
    description="A hexagonal architecture implementation for a car rental service.",
    version="0.1.0",
)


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
