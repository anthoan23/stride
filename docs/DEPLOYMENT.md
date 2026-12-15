# Despliegue

- **Estado:** scaffold con Docker
- **Última actualización:** 2026-12-15
- **Objetivo:** demo pública reproducible y fácil de actualizar

## 1. Entornos

| Entorno | Frontend | API | Qdrant | Datos |
|---|---|---|---|---|
| Local | `next dev` | `flask run` | Docker | `data/` local |
| Demo | Vercel | VPS o Fly.io | VPS o Qdrant Cloud | Volumen o almacenamiento de objetos |

## 2. Desarrollo local

### 2.1 Requisitos

- Docker + Docker Compose.
- Python 3.12 (gestionado con `uv`).
- Node.js 22+.
- ~2 GB de RAM libres para CLIP + Qdrant.

### 2.2 Servicios

`docker-compose.yml` actual:

```yaml
services:
  api:
    build:
      context: ./backend
    ports:
      - "8000:8000"
    environment:
      APP_ENV: production
      QDRANT_URL: http://qdrant:6333
    env_file:
      - .env
    depends_on:
      - qdrant
    healthcheck:
      test:
        - CMD
        - python
        - -c
        - "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health')"
      interval: 10s
      timeout: 3s
      retries: 5
      start_period: 10s
    restart: unless-stopped

  qdrant:
    image: qdrant/qdrant:v1.15.3
    ports:
      - "6333:6333"
    volumes:
      - qdrant_data:/qdrant/storage
    restart: unless-stopped

volumes:
  qdrant_data:
```

`env_file` requiere que exista `.env`. Copia `.env.example` a `.env` y rellena los marcadores antes de arrancar. Los valores definidos en `environment` tienen prioridad sobre el archivo.

### 2.3 Comandos

Arranque actual con Docker:

```bash
cp .env.example .env
# edita .env y sustituye cada <...> por su valor
docker compose up --build -d   # API + Qdrant
docker compose logs -f api     # logs de gunicorn
docker compose down            # apaga los servicios
```

También puedes usar `make up`, `make logs` y `make down`.

Alternativa local sin Docker:

```bash
cp .env.example .env   # en la raíz del repo; `.env` está ignorado por git
# edita .env y sustituye cada <...> por su valor
cd backend
uv sync
uv run flask --app app run --port 8000
```

El catálogo (`data/products.parquet`) y las imágenes (`data/images/`) ya están generados en local y no se versionan. El pipeline temporal de descarga no forma parte del repositorio. Comandos previstos para el MVP (la ingesta a Qdrant todavía no existe):

```bash
make ingest      # indexa el catálogo en Qdrant (pendiente)
make dev         # backend + frontend en modo desarrollo (pendiente)
make benchmark   # evaluación de búsqueda (pendiente)
```

El scaffold actual ya incluye `make test` y `make lint`.

### 2.4 Orden de arranque

1. `docker compose up --build -d` (Qdrant + API).
2. Aportar el catálogo local (`data/products.parquet` y `data/images/`) al volumen; cuando exista, ejecutar `make ingest` para cargar Qdrant.
3. `make dev` (frontend en `http://localhost:3000`; pendiente).
4. Verificar `GET /api/health`.

En el scaffold actual la API no consulta Qdrant todavía. Cuando exista la búsqueda, el health check debe indicar si Qdrant no responde.

## 3. Variables de entorno

| Variable | Ejemplo | Descripción |
|---|---|---|
| `APP_ENV` | `development` | Entorno: `development`, `production` o `test`. |
| `PORT` | `8000` | Puerto de Flask. |
| `QDRANT_URL` | `http://localhost:6333` | URL de Qdrant. |
| `QDRANT_API_KEY` | vacío | API key si es Qdrant Cloud; vacía para Qdrant local. |
| `QDRANT_COLLECTION` | `products` | Nombre de la colección. |
| `CLIP_MODEL` | `sentence-transformers/clip-ViT-B-32` | Modelo de embeddings. |
| `IMAGE_DIR` | `./data/images` | Imágenes WebP. |
| `MAX_UPLOAD_MB` | `8` | Límite de subida. |
| `CORS_ORIGINS` | `http://localhost:3000` | Orígenes permitidos. |
| `DEMO_CURRENCY` | `USD` | Moneda de precios demo. |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | URL pública de la API (solo frontend). |

`.env.example` contiene marcadores `<...>`: copia el archivo a `.env` y sustituye cada marcador. `.env` está ignorado por git. El backend carga `.env` automáticamente y las variables de entorno reales tienen prioridad. Si falta una variable o queda un marcador sin sustituir, su valor es una cadena vacía.

## 4. Imagen Docker del backend

- Base: `python:3.12-slim`.
- Docker instala el runtime desde `requirements.txt`, generado con `make requirements` a partir de `uv.lock`.
- gunicorn con un worker y varios hilos.

```dockerfile
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY wsgi.py ./

RUN useradd --create-home --uid 10001 appuser
USER appuser

EXPOSE 8000

CMD ["gunicorn", "wsgi:app", \
     "--worker-class", "gthread", \
     "--workers", "1", \
     "--threads", "8", \
     "--bind", "0.0.0.0:8000", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]
```

Notas:

- `--workers 1` a propósito: cada worker cargará CLIP (~350 MB) cuando exista la búsqueda.
- `gthread` es necesario para que `--threads` tenga efecto.
- Cuando se añada CLIP/torch CPU, la imagen crecerá varios cientos de MB.
- No incluir `data/` en la imagen; montar un volumen.
- `requirements.txt` solo contiene dependencias de runtime; pytest y ruff quedan fuera de la imagen.

## 5. Topología de demo

```mermaid
flowchart LR
    U[Usuario] --> V[Vercel<br/>Next.js]
    V -->|HTTPS| A[VPS<br/>Flask + gunicorn]
    A --> Q[(Qdrant)]
    A --> I[(Volumen de imágenes)]
    A --> M[CLIP en memoria]
```

### Opción A — VPS único (recomendada para el MVP)

- 2 GB RAM, 2 vCPU, 40 GB disco.
- Docker Compose con `api` + `qdrant`.
- Volumen para `data/images`.
- Nginx o Caddy como proxy inverso con HTTPS.
- Frontend en Vercel.

### Opción B — Qdrant Cloud + API gestionada

- Qdrant Cloud para la base vectorial.
- API en Fly.io/Render con un volumen para imágenes o almacenamiento de objetos.
- Más simple de escalar, más piezas que configurar.

### Opción C — Todo local + GIF

- Si el deploy falla, el README con GIF y capturas sigue siendo válido.
- No es el objetivo, pero es un plan B honesto.

## 6. Imágenes y datos

- `data/images/` ya está generado y no se versiona.
- En producción, montar un volumen persistente o subir las imágenes a S3/R2.
- Conserva una copia del catálogo y de las imágenes fuera del repositorio; el pipeline temporal de descarga no se incluye.
- La colección de Qdrant se puede recrear desde el manifiesto + imágenes.

## 7. Despliegue del frontend

- Repositorio en GitHub → Vercel.
- Root directory: `frontend/`.
- Build: `npm run build`.
- Variable `NEXT_PUBLIC_API_URL` apuntando a la API pública.
- Dominio personalizado opcional.
- Cache de imágenes estáticas.

## 8. Despliegue del backend

1. Provisionar VPS y Docker.
2. Clonar el repo.
3. Crear `.env` a partir de `.env.example` y rellenar las variables de producción.
4. `docker compose up -d --build`.
5. Aportar el catálogo local (`data/products.parquet` y `data/images/`) al volumen. La ingesta a Qdrant (`make ingest`) queda pendiente.
6. Configurar proxy inverso y HTTPS.
7. Verificar `/api/health`.
8. Configurar reinicio automático (`restart: unless-stopped`).

## 9. CI/CD

Pipeline mínimo:

- **CI:** lint + tests + build en cada push/PR.
- **CD:** manual al principio; opcional auto-deploy del frontend en Vercel.
- **Backend:** build de imagen y push a GHCR, luego pull en el VPS (futuro).
- **Migraciones:** no hay base relacional en el MVP; la colección se recrea con la ingesta.

## 10. Salud, backups y rollback

### Health check

- `GET /api/health` debe devolver `200` con Qdrant y modelo OK.
- Configurar el proxy para no enviar tráfico si el health falla.

### Backups

- Qdrant: snapshot si se quiere preservar la colección.
- Imágenes y catálogo local: conservar una copia; no se reconstruyen desde el repositorio.
- SQLite de analítica: backup opcional.

### Rollback

- Frontend: redeploy de la versión anterior en Vercel.
- Backend: imagen anterior etiquetada.
- Qdrant: recrear la colección con la ingesta; el tiempo de recuperación es aceptable para una demo.

## 11. Seguridad en producción

- HTTPS obligatorio.
- CORS solo al dominio del frontend.
- Límite de subida y validación de imágenes.
- Sin secretos en el repositorio.
- Firewall: solo 80/443 públicos; Qdrant no expuesto a internet.
- Rate limiting en el proxy como mejora.
- Logs sin datos sensibles.
- Actualizaciones de dependencias periódicas.

## 12. Costes orientativos

- Frontend: tier gratuito de Vercel.
- VPS 2 GB: unos pocos euros al mes.
- Qdrant Cloud: tier gratuito si se opta por la opción B.
- Dominio: opcional.

Los costes exactos dependen del proveedor y de la fecha; se revisarán al desplegar.

## 13. Checklist de demo pública

- [ ] URL del frontend funciona.
- [ ] `/api/health` responde.
- [ ] Búsqueda por texto devuelve resultados.
- [ ] Búsqueda por foto devuelve resultados.
- [ ] Quiz redirige correctamente.
- [ ] Filtros y URL funcionan.
- [ ] Imágenes cargan rápido.
- [ ] Atribución y disclaimer visibles.
- [ ] README con URL y GIF.
- [ ] No hay errores en la consola del navegador.

## 14. Enlaces

- [Arquitectura](ARCHITECTURE.md)
- [Calidad](QUALITY.md)
- [Roadmap](ROADMAP.md)
- [Atribución](../ATTRIBUTION.md)
