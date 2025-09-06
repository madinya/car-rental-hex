.PHONY: help setup lint test test-ci run-dev

# ====================================================================================
# HELP
# ====================================================================================
help:
	@echo "Usage: make <command>"
	@echo ""
	@echo "Commands:"
	@echo "  setup         Install dependencies and pre-commit hooks."
	@echo "  lint          Run the linter and code formatter."
	@echo "  test          Run the test suite with coverage report."
	@echo "  test-ci       Run tests with a strict 80% coverage check (for CI)."
	@echo "  run-dev       Start the application and its dependencies using Docker Compose."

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
	@echo ">> Running linter and formatter..."
	@poetry run ruff check . --fix
	@poetry run ruff format .
	@poetry run mypy .


test:
	@echo ">> Running tests with coverage..."
	@poetry run pytest --cov

# --- NEW COMMAND FOR CI ---
test-ci:
	@echo ">> Running tests with strict 80% coverage check..."
	@poetry run pytest --cov --cov-fail-under=80

run-dev:
	@echo ">> Starting development environment..."
	@docker-compose up --build -d
