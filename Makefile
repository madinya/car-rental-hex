.PHONY: help setup lint test run-dev

# ====================================================================================
# HELP
# ====================================================================================

help:
	@echo "Available commands:"
	@echo "  setup      : Install dependencies and setup pre-commit hooks."
	@echo "  lint       : Run the linter and formatter."
	@echo "  test       : Run the test suite with coverage."
	@echo "  run-dev    : Start the application using Docker Compose."


# ====================================================================================
# DEVELOPMENT
# ====================================================================================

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
	@echo ">> Running formatter..."
	@poetry run ruff format .
	@echo ">> Running linter..."
	@poetry run ruff check --fix .
	@echo ">> Running static type checker..."
	@poetry run mypy .

test:
	@echo ">> Running test suite..."
	@poetry run pytest -n auto --cov=src/car_rental --cov-report=term-missing

run-dev:
	@echo ">> Starting application with Docker Compose..."
	@docker-compose up --build
