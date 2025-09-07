
FROM python:3.12-slim-bookworm AS builder

ENV POETRY_NO_INTERACTION=1 \
    POETRY_CACHE_DIR=/tmp/poetry_cache

RUN pip install poetry==1.8.2
RUN poetry config virtualenvs.in-project true

WORKDIR /app
COPY poetry.lock pyproject.toml ./
RUN poetry install --without dev --no-root


FROM python:3.12-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

ENV PYTHONPATH="${PYTHONPATH}:/app/src"

RUN pip install poetry==1.8.2

RUN addgroup --system appgroup && adduser --system --ingroup appgroup appuser
USER appuser
WORKDIR /app

COPY --from=builder /app/.venv /app/.venv

COPY pyproject.toml .
COPY ./src ./src
COPY alembic.ini .
COPY alembic ./alembic

EXPOSE 8000

CMD ["uvicorn", "car_rental.infrastructure.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
