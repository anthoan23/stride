.PHONY: api test lint fmt

api:
	cd backend && uv run flask --app app run --port 8000

test:
	cd backend && uv run pytest

lint:
	cd backend && uv run ruff check .

fmt:
	cd backend && uv run ruff format .
