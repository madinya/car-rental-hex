# Dockerfile

# --- Stage 1: Builder ---
# This stage installs all production dependencies directly into the system Python site-packages.
FROM python:3.12-slim-bookworm AS builder

# Set environment variables for Poetry
ENV POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_CREATE=false \
    POETRY_CACHE_DIR=/tmp/poetry_cache

# Install a specific, modern version of Poetry
RUN pip install poetry==1.8.2

# Copy only the files needed to install dependencies
WORKDIR /app
COPY poetry.lock pyproject.toml ./

# Install only production dependencies into the system python
RUN poetry install --without dev --no-root


# --- Stage 2: Final Image ---
# This stage creates the final, lean image for production.
FROM python:3.12-slim-bookworm

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Create a non-root user for security
RUN addgroup --system appgroup && adduser --system --ingroup appgroup appuser
USER appuser
WORKDIR /app

# Copy the installed packages and executables from the builder stage
COPY --from=builder /usr/local /usr/local

# Copy the application source code
COPY ./src .

# Expose the port the app will run on
EXPOSE 8000

# Set the command to run the application.
# uvicorn will be found in /usr/local/bin, which is on the PATH by default.
CMD ["uvicorn", "car_rental.infrastructure.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
