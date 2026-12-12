.PHONY: api test lint fmt up down logs build requirements

api:
	cd backend && uv run flask --app app run --port 8000

test:
	cd backend && uv run pytest

lint:
	cd backend && uv run ruff check .

fmt:
	cd backend && uv run ruff format .

up:
	docker compose up --build -d

down:
	docker compose down

logs:
	docker compose logs -f api

build:
	docker compose build

requirements:
	cd backend && uv export --frozen --no-dev --format requirements-txt --no-hashes > requirements.txt
