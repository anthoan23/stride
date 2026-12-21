.PHONY: up down logs lint fmt requirements

# Construye y levanta la app en http://localhost:8000
up:
	docker compose up --build -d

down:
	docker compose down

logs:
	docker compose logs -f web

# Calidad (requiere uv en local)
lint:
	uv run --project backend ruff check .

fmt:
	uv run --project backend ruff format .

# Regenera requirements.txt (runtime de Docker) desde uv.lock.
requirements:
	cd backend && uv export --frozen --no-dev --format requirements-txt --no-hashes > requirements.txt
