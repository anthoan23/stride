# Stride

**Encuentra tu par.**

Buscador visual de calzado para tiendas: el cliente sube una foto, describe un estilo o responde un quiz, y Stride le devuelve los modelos que encajan — con marca, modelo, color, material y categoría.

![Estado](https://img.shields.io/badge/estado-datos%20locales-0F766E)
![Stack](https://img.shields.io/badge/stack-Flask%20%C2%B7%20Qdrant%20%C2%B7%20CLIP%20%C2%B7%20Next.js-1C1917)
![Licencia](https://img.shields.io/badge/licencia-MIT-B45309)

> **Estado:** documentación completa, scaffold del backend y catálogo local generado (12.000 productos, imágenes WebP y `products.parquet`). Los scripts temporales de descarga no se conservan en el repositorio. La búsqueda, el frontend y el despliegue aún no están implementados.

---

## English summary

Stride is a visual product discovery engine for footwear retail. Shoppers can search by photo, by text, or through a short style quiz; results show brand, model, color, material and category. Planned stack: Flask, Qdrant, CLIP and Next.js. This repository currently contains the documentation, a minimal Flask scaffold and a locally generated 12,000-product catalog (parquet + WebP images); the search engine and frontend are not implemented yet.

---

## El problema

En una zapatería, muchos clientes no saben el nombre del modelo que buscan:

- Tienen una **foto** (una captura de Instagram, una foto de un amigo, un escaparate) pero no el nombre.
- Tienen un **estilo en mente** ("algo minimalista", "para una boda", "botas marrones") pero no el vocabulario técnico.
- El buscador de la tienda solo encuentra coincidencias exactas de texto, así que devuelve cero resultados o productos irrelevantes.

El resultado es tiempo perdido para el cliente y para el personal, y ventas que se van a otra tienda.

## La solución

Stride ofrece tres formas de buscar hasta llegar al mismo catálogo:

1. **Por foto** — el cliente sube una imagen y recibe los zapatos visualmente más parecidos.
2. **Por texto** — búsqueda semántica e híbrida: "botas chelsea negras", "sneakers blancas minimalistas".
3. **Por estilo** — un quiz de tres pasos (ocasión, estilo y color) para quien no sabe qué buscar.

Cada resultado muestra lo que el cliente no sabía: **marca, modelo, color, material, categoría** y una indicación de similitud. Desde el detalle puede seguir explorando con "más como este".

### Flujo de demo

```mermaid
flowchart LR
    A[Cliente] -->|sube una foto| B[Stride]
    A -->|escribe un estilo| B
    A -->|responde el quiz| B
    B --> C[Resultados con modelo, marca y atributos]
    C --> D[Más como este]
```

**Historia para el README:** una clienta ve unos tenis en una foto, no sabe el modelo, los sube a Stride y encuentra el par — o uno muy parecido — en menos de diez segundos.

## Stack

| Capa | Tecnología | Por qué |
|---|---|---|
| Frontend | Next.js + Tailwind CSS | UI de tienda rápida, responsive y fácil de desplegar en Vercel. |
| API | Flask 3 + Pydantic + gunicorn | Framework conocido, app factory y blueprints; Pydantic valida los requests. |
| Base vectorial | Qdrant | Búsqueda híbrida densa + BM25, filtros por payload y cuantización. |
| Embeddings | CLIP ViT-B-32 (`sentence-transformers`) | Texto e imágenes comparten espacio vectorial; funciona en CPU. |
| Datos | StockX vía Packet | Catálogo real de 16 marcas, imágenes de producto y metadatos normalizados. |
| Infra local | Docker Compose | Qdrant y API reproducibles con un comando. |

## Arquitectura

```mermaid
flowchart LR
    subgraph Cliente
        FE[Next.js + Tailwind]
    end
    subgraph Servidor
        API[Flask API]
        EMB[CLIP ViT-B-32]
    end
    QD[(Qdrant)]
    subgraph Offline[Pipeline offline]
        SRC[(StockX vía Packet)]
        ING[Descarga y normalización]
    end
    FE -->|texto, filtros o foto| API
    API --> EMB
    API --> QD
    SRC --> ING
    ING --> EMB
    ING --> QD
```

El detalle de componentes, flujos y decisiones está en [Arquitectura](docs/ARCHITECTURE.md).

## Estructura prevista del repositorio

```text
stride/
├── README.md
├── ATTRIBUTION.md
├── CONTRIBUTING.md
├── CHANGELOG.md
├── LICENSE
├── Makefile
├── docker-compose.yml
├── .env.example        # plantilla con marcadores; el `.env` real está ignorado
├── docs/
│   ├── PRODUCT.md
│   ├── ARCHITECTURE.md
│   ├── DATA.md
│   ├── SEARCH.md
│   ├── API.md
│   ├── FRONTEND.md
│   ├── ROADMAP.md
│   ├── DECISIONS.md
│   ├── QUALITY.md
│   ├── DEPLOYMENT.md
│   └── GLOSSARY.md
├── backend/            # scaffold Flask (app factory, health, Hola mundo)
│   ├── app/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── pyproject.toml
│   ├── uv.lock
│   └── wsgi.py
├── frontend/           # pendiente de implementación
└── data/               # ignorado por git; generado en local
    ├── images/         # WebP de hasta 640 px
    └── products.parquet
```

> `backend/` ya existe. `frontend/` sigue siendo parte del plan. `data/` contiene el catálogo y las imágenes ya generados en local.

## Arranque con Docker

Requiere Docker + Docker Compose con el daemon iniciado. Copia la plantilla y rellena los marcadores antes de arrancar:

```bash
cp .env.example .env
# edita .env y sustituye cada <...> por su valor
docker compose up --build -d
```

- Home: <http://localhost:8000>
- Health: <http://localhost:8000/api/health>
- Qdrant: <http://localhost:6333/dashboard>
- Logs: `docker compose logs -f api`
- Apagar: `docker compose down`

Docker instala las dependencias desde `backend/requirements.txt`. `pyproject.toml` y `uv.lock` quedan para el desarrollo local con `uv`. Qdrant queda levantado para el siguiente paso, aunque la API todavía no lo consulta.

Compose requiere que exista `.env`. Los valores definidos en `environment` dentro de `docker-compose.yml` tienen prioridad sobre el archivo.

## Desarrollo local sin Docker

Requisitos: [`uv`](https://docs.astral.sh/uv/) (gestiona Python 3.12 automáticamente).

```bash
cp .env.example .env   # en la raíz; `.env` está ignorado por git
# edita .env y sustituye cada <...> por su valor
cd backend
uv sync
uv run flask --app app run --port 8000
```

El scaffold carga `.env` automáticamente (desde la raíz o desde `backend/`). Las variables de entorno reales siempre tienen prioridad sobre el archivo. Si falta una variable o queda un marcador sin sustituir, su valor es una cadena vacía.

- Home: <http://localhost:8000>
- Health: <http://localhost:8000/api/health>
- Tests: `cd backend && uv run pytest`
- Lint: `cd backend && uv run ruff check .`

Desde la raíz también puedes usar `make api`, `make test`, `make lint`, `make up`, `make down` y `make logs`.

### Catálogo local

El catálogo y las imágenes ya están generados en `data/` y no se versionan. Los scripts temporales de descarga y normalización ya no forman parte del repositorio; consulta [Datos](docs/DATA.md) para la fuente, el esquema y la atribución.

## Documentación

| Documento | Contenido |
|---|---|
| [Producto](docs/PRODUCT.md) | Problema, usuarios, user stories, alcance y métricas. |
| [Arquitectura](docs/ARCHITECTURE.md) | Componentes, flujos, stack, configuración y despliegue. |
| [Datos](docs/DATA.md) | Fuente StockX/Packet, cuotas, filtrado, normalización y esquema. |
| [Búsqueda](docs/SEARCH.md) | CLIP, Qdrant, híbrida con RRF y plan de evaluación. |
| [API](docs/API.md) | Contrato de endpoints, ejemplos y errores. |
| [Frontend](docs/FRONTEND.md) | Rutas, UX, sistema de diseño y copy en español. |
| [Roadmap](docs/ROADMAP.md) | Plan de 10 días, milestones y criterios de cierre. |
| [Decisiones](docs/DECISIONS.md) | ADRs con contexto, decisión y consecuencias. |
| [Calidad](docs/QUALITY.md) | Testing, CI, seguridad, accesibilidad y performance. |
| [Despliegue](docs/DEPLOYMENT.md) | Docker, variables de entorno y topología de demo. |
| [Glosario](docs/GLOSSARY.md) | Términos clave del proyecto. |
| [Atribución](ATTRIBUTION.md) | Créditos del dataset y licencias. |
| [Contribución](CONTRIBUTING.md) | Convenciones de commits, ramas y documentación. |

## Dataset

El catálogo de demostración sale de **StockX a través de Packet**:

- **12.000 productos** de 16 marcas: Nike, Adidas, Jordan, New Balance, Puma, ASICS, Vans, Converse, Reebok, Timberland, Birkenstock, Crocs, Under Armour, On, Dr. Martens y UGG.
- Cuotas por marca para evitar que una sola domine el catálogo.
- Imágenes convertidas a **WebP de 640 px** y manifiesto `data/products.parquet`.
- Color, categoría, material y género normalizados; precio demo determinista y etiquetado.
- La fuente no tiene licencia abierta: es una demo de portafolio, sin redistribución. Créditos en [ATTRIBUTION.md](ATTRIBUTION.md).

Los detalles de descarga, filtrado y esquema están en [Datos](docs/DATA.md).

## Plan en una mirada

| Día | Entregable |
|---|---|
| 1 | Descarga Packet/StockX + imágenes WebP + `products.parquet`. |
| 2 | Embeddings (~12.000 productos) + normalización final + Qdrant. |
| 3 | API Flask: búsqueda por texto, por foto, facetas y tests. |
| 4 | Home + resultados + filtros. |
| 5 | Detalle + "más como este" + subida de foto. |
| 6 | Quiz de estilo + pulido responsive. |
| 7 | Evaluación dense vs híbrida + cuantización. |
| 8 | Despliegue + README final + GIF. |
| 9-10 | CI, analítica opcional y margen. |

El plan completo, con criterios de aceptación, está en [Roadmap](docs/ROADMAP.md).

## Aviso de demostración

- **Precios:** la demo usa precios sintéticos, generados de forma determinista y marcados como "precio de demostración". No son ofertas reales.
- **Afiliación:** este proyecto no está afiliado a StockX, Packet ni a las marcas del catálogo. Las marcas y los nombres de producto pertenecen a sus propietarios.
- **Datos:** el catálogo se usa solo para la demo, sin redistribución. Consulta [ATTRIBUTION.md](ATTRIBUTION.md).

## Licencia

El código y la documentación de este repositorio se publican bajo la licencia [MIT](LICENSE). El catálogo, las imágenes y las marcas de terceros **no** están cubiertos por la MIT y se rigen por sus propios términos.
