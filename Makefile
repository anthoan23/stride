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

# Exporta el lock a requirements.txt (runtime de Docker). El filtro
# excluye nvidia-* y triton: son dependencias CUDA de la rueda de torch
# en PyPI y el Dockerfile instala torch desde el índice CPU, que no las
# necesita (proyecto CPU-only).
requirements:
	cd backend && uv export --frozen --no-dev --format requirements-txt --no-hashes | grep -vE '^(nvidia-|pytorch-triton|triton==)' > requirements.txt
