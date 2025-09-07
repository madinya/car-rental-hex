.PHONY: help setup lint test test-ci run-dev migrate downgrade

help:
	@echo "Usage: make <command>"
	@echo ""
	@echo "Commands:"
	@echo "  setup         Install dependencies and pre-commit hooks."
	@echo "  lint          Run the linter, formatter, and type checker."
	@echo "  test          Run the test suite with coverage report."
	@echo "  test-ci       Run tests with a strict 80% coverage check (for CI)."
	@echo "  run-dev       Start the application and its dependencies using Docker Compose."
	@echo "  migrate       Run database migrations against the Docker database."
	@echo "  downgrade     Revert all database migrations."



setup:
	@echo ">> Installing dependencies with Poetry..."
	@poetry install
	@echo ">> Installing pre-commit hooks..."
	@poetry run pre-commit install --hook-type pre-commit --hook-type pre-push
	@echo ">> Checking for Talisman installation..."
	@if ! command -v .bin/talisman &> /dev/null; then \
		echo ">> Talisman not found. Installing locally to .bin/ ..."; \
		curl --silent -L https://github.com/thoughtworks/talisman/releases/latest/download/talisman_macos_amd64 -o talisman; \
		chmod +x talisman; \
		mkdir -p .bin; \
		mv talisman .bin/; \
	else \
		echo ">> Talisman is already installed locally."; \
	fi
	@echo "✅ Environment is ready!"

lint:
	@echo ">> Running linter, formatter, and type checker..."
	@poetry run ruff check . --fix
	@poetry run ruff format .
	@poetry run mypy .

test:
	@echo ">> Running tests with coverage..."
	@poetry run pytest --cov

test-ci:
	@echo ">> Running tests with strict 80% coverage check..."
	@poetry run pytest --cov --cov-fail-under=80

run-dev:
	@echo ">> Starting development environment..."
	@docker-compose up --build -d

migrate:
	@echo ">> Running database migrations..."
	@docker-compose exec app /usr/local/bin/poetry run alembic upgrade head

downgrade:
	@echo ">> Reverting all database migrations..."
	@docker-compose exec app /usr/local/bin/poetry run alembic downgrade base
