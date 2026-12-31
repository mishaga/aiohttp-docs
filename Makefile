.PHONY: deps lock lint typecheck test test-ci test-report pre-commit update-swagger

deps:
	uv sync --frozen --all-extras --dev

lock:
	uv lock --upgrade

lint:
	uv run ruff check --fix
	uv run ruff format

typecheck:
	uv run mypy

test:
	uv run pytest

test-ci:
	uv run pytest -p no:warnings --cov=aiohttp_docs

test-report:
	uv run pytest -p no:warnings --cov=aiohttp_docs --cov-report=html

pre-commit:
	uv run pre-commit install

update-swagger:
	uv run -m tools.update_swagger_ui
