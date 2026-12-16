# Arquitectura

- **Estado:** scaffold del backend + catálogo local generado
- **Última actualización:** 2026-12-15

## 1. Vista general

Stride es una aplicación web con tres piezas principales:

1. **Frontend** (Next.js) para la experiencia de tienda.
2. **API** (Flask) que valida requests, genera embeddings y consulta Qdrant.
3. **Base vectorial** (Qdrant) que almacena productos y permite búsqueda híbrida con filtros.

La ingesta es un proceso **offline** que descarga el catálogo, normaliza metadatos, calcula embeddings y carga los puntos en Qdrant.

```mermaid
flowchart LR
    subgraph Usuario
        B[Navegador]
    end
    subgraph Frontend[Next.js]
        FE[App Router + Tailwind]
    end
    subgraph Backend[Flask]
        API[API REST /api]
        EMB[CLIP ViT-B-32]
    end
    QD[(Qdrant)]
    subgraph Offline[Ingesta offline]
        DATA[(Catálogo local: products.parquet + imágenes WebP)]
        ING[Embeddings + upsert]
    end
    B --> FE
    FE -->|HTTPS / JSON| API
    API --> EMB
    API --> QD
    DATA --> ING
    ING --> EMB
    ING --> QD
```

## 2. Componentes

### 2.1 Frontend

- **Framework:** Next.js (App Router) + TypeScript + Tailwind CSS.
- **Render:** páginas de servidor para el shell y componentes cliente para búsqueda, filtros y subida de imagen.
- **Estado:** URL como fuente de verdad (`?q=`, `?categoria=`, `?color=`, etc.) para que las búsquedas sean compartibles.
- **Imágenes:** `next/image` con lazy loading, tamaños responsive y formatos modernos.
- **API client:** capa única en `lib/api.ts` con tipos compartidos.
- **Accesibilidad:** navegación por teclado, foco visible, `alt` descriptivo y contraste AA.

### 2.2 API

- **Framework:** Flask 3 con patrón app factory y blueprints.
- **Validación:** Pydantic v2 para requests y respuestas.
- **Servidor de producción:** gunicorn con **un worker** y varios hilos; cada worker cargaría CLIP en memoria (~350 MB).
- **Responsabilidades:**
  - Validar y normalizar la entrada.
  - Generar el embedding de texto o de imagen.
  - Construir filtros de Qdrant.
  - Ejecutar la consulta (densa, híbrida o similares).
  - Formatear resultados y facetas.
  - Servir imágenes locales de la demo.
- **Sin estado de sesión:** no hay login en el MVP.

### 2.3 Runtime de embeddings

- **Modelo:** `sentence-transformers/clip-ViT-B-32`.
- **Dimensión:** 512.
- **Similitud:** coseno; los vectores se normalizan a norma L2.
- **Carga:** singleton perezoso al primer request (o al arrancar) para no cargar el modelo en tareas que no lo necesitan.
- **Texto e imagen:** el mismo modelo genera ambos embeddings, lo que permite comparar una foto con una consulta de texto.
- **CPU:** el modelo corre en CPU; se usan batches durante la ingesta.

### 2.4 Qdrant

- **Colección:** `products`.
- **Vectores nombrados:**
  - `clip`: denso, 512 dimensiones, distancia coseno.
  - `bm25`: disperso, generado por Qdrant a partir del texto (`Qdrant/bm25`).
- **Payload:** atributos del producto (título, marca, modelo, color, material, categoría, género, precio demo, ruta de imagen).
- **Índices de payload:** categoría, color, marca, material, género, estilo y precio.
- **Cuantización:** escalar int8 con `rescore=True` para reducir memoria sin perder demasiada calidad.
- **Persistencia:** volumen Docker en local; volumen o instancia gestionada en producción.

### 2.5 Preparación del catálogo

El catálogo local ya está generado con un pipeline temporal que no se conserva en el repositorio:

1. Descarga de metadatos de StockX vía Packet (14.400 productos de 16 marcas).
2. Normalización de atributos y generación de precios demo deterministas.
3. Descarga de imágenes de `images.stockx.com`, redimensionado a un máximo de 640 px y conversión a WebP.
4. Selección de las cuotas por marca y escritura de `data/products.parquet`.

La ingesta pendiente parte de `data/products.parquet` y `data/images/`:

1. Calcular embeddings CLIP por lotes y cachearlos en disco (pendiente).
2. Hacer upsert en Qdrant con IDs deterministas (pendiente).

### 2.6 Almacenamiento local

```text
data/
├── images/              # WebP de hasta 640 px (ignorado por git)
├── embeddings/          # cache .npy (ignorado por git)
├── products.parquet     # manifiesto normalizado (ignorado por git)
└── benchmark/           # queries y resultados de evaluación
```

Nada de `data/` se versiona. Las imágenes y el catálogo ya están generados en local.

## 3. Flujos

### 3.1 Búsqueda por texto

```mermaid
sequenceDiagram
    participant U as Usuario
    participant FE as Next.js
    participant API as Flask
    participant EMB as CLIP
    participant QD as Qdrant
    U->>FE: Escribe "botas chelsea negras"
    FE->>API: POST /api/search/text
    API->>API: Valida y normaliza filtros
    API->>EMB: Embedding del texto
    EMB-->>API: Vector 512d
    API->>QD: query_points(dense + BM25, RRF, filtros)
    QD-->>API: Puntos con score
    API-->>FE: Resultados + facetas + latencia
    FE-->>U: Grid de productos
```

**Decisión clave:** la búsqueda de texto es híbrida. La parte densa captura el significado ("botas altas" ≈ "botas chelsea"); la parte BM25 captura nombres exactos de modelo y marcas ("Air Force 1", "Chelsea"). Se fusionan con Reciprocal Rank Fusion.

### 3.2 Búsqueda por imagen

```mermaid
sequenceDiagram
    participant U as Usuario
    participant FE as Next.js
    participant API as Flask
    participant EMB as CLIP
    participant QD as Qdrant
    U->>FE: Sube una foto
    FE->>API: POST /api/search/image (multipart)
    API->>API: Valida MIME y tamaño
    API->>EMB: Embedding de la imagen
    EMB-->>API: Vector 512d
    API->>QD: Búsqueda densa + filtros
    QD-->>API: Productos cercanos
    API-->>FE: Resultados (score coseno)
    FE-->>U: Grid con vista previa
```

La búsqueda por imagen es **solo densa** porque no existe una consulta de texto para BM25. Los filtros de catálogo siguen aplicándose.

### 3.3 Quiz de estilo

El quiz no es un endpoint distinto: el frontend compone una consulta de texto y filtros.

```text
Ocasión: Fiesta      → texto "elegante"
Estilo: Clásico      → texto "clásico"
Color: Negro         → filtro color=black
```

El resultado llama a `POST /api/search/text`. Esto mantiene una sola ruta de búsqueda y permite editar la consulta después.

### 3.4 Ingesta

```mermaid
flowchart LR
    A[Packet: StockX products] --> B[Filtrar por marca]
    B --> C[Paginar por rank]
    C --> D[Normalizar metadatos]
    D --> E[Descargar imágenes]
    E --> F[Redimensionar 640px WebP]
    F --> G[Seleccionar cuotas]
    G --> H[products.parquet]
    H --> I[Embeddings CLIP]
    I --> J[Upsert en Qdrant]
```

> La descarga y la normalización ya se completaron con un pipeline temporal que no se conserva. La ingesta pendiente parte de `data/products.parquet` y `data/images/` (pasos H–J).

## 4. Stack y rationale

| Decisión | Elección | Alternativas | Motivo |
|---|---|---|---|
| API | Flask 3 | FastAPI | Preferencia del proyecto; app factory + blueprints mantienen orden. |
| Validación | Pydantic v2 | Marshmallow | Tipos claros, buena integración con Python moderno. |
| Vector DB | Qdrant | Chroma, pgvector | Híbrida nativa, filtros, cuantización y despliegue sencillo. |
| Embeddings | CLIP ViT-B-32 | SigLIP, CLIP ViT-L/14 | Buen equilibrio calidad/CPU; suficiente para el demo. |
| Frontend | Next.js + Tailwind | Vite + React | Rutas, imágenes optimizadas y despliegue en Vercel. |
| Datos | StockX vía Packet | ABO, Zappos50K, Myntra, Unsplash | Catálogo real de 16 marcas; ABO no tiene Nike ni Adidas. |
| Idioma UI | Español | Inglés | Decisión del proyecto; README con resumen en inglés. |

## 5. Estructura prevista del repositorio

```text
stride/
├── docker-compose.yml          # api + qdrant (existente)
├── Makefile                    # atajos de desarrollo (existente)
├── .env.example                # plantilla con marcadores (el .env real está ignorado)
├── backend/
│   ├── pyproject.toml          # existente
│   ├── uv.lock                 # existente
│   ├── requirements.txt        # runtime para Docker
│   ├── Dockerfile              # existente
│   ├── wsgi.py                 # existente
│   ├── app/
│   │   ├── __init__.py         # create_app
│   │   ├── config.py
│   │   ├── blueprints/
│   │   │   ├── health.py       # GET /api/health
│   │   │   ├── index.py        # GET / (Hola mundo)
│   │   │   └── search.py       # pendiente
│   │   ├── services/            # lógica de negocio (clases y métodos, sin Flask)
│   │   │   ├── embeddings.py    # pendiente
│   │   │   └── qdrant_store.py  # pendiente
│   │   ├── schemas.py           # pendiente (validación de la API)
│   │   ├── static/
│   │   └── templates/
│   └── tests/
├── frontend/
│   ├── app/
│   ├── components/
│   ├── lib/api.ts
│   └── public/
└── data/                       # ignorado por git
```

> El scaffold del backend y el catálogo local ya existen (`backend/`, `data/`). `frontend/`, los embeddings y la ingesta en Qdrant siguen siendo parte del plan.
> Convención de capas: `blueprints/` contiene solo la capa HTTP (endpoints delgados); la lógica de negocio (clases y métodos) vive en `services/` como Python puro, sin depender de Flask, para poder testearla sin levantar la app.

## 6. Configuración

El backend carga `.env` automáticamente desde la raíz del repo o desde `backend/`; las variables de entorno reales tienen prioridad. `.env.example` es una plantilla con marcadores `<...>`: cópiala a `.env` y rellénala. Si falta una variable o queda un marcador sin sustituir, su valor es una cadena vacía.

| Variable | Uso | Si falta |
|---|---|---|
| `APP_ENV` | `development` / `production` / `test` | `""` |
| `PORT` | Puerto de Flask | `""` |
| `QDRANT_URL` | URL de Qdrant | `""` |
| `QDRANT_API_KEY` | API key si Qdrant Cloud | `""` |
| `QDRANT_COLLECTION` | Nombre de la colección | `""` |
| `CLIP_MODEL` | Modelo de embeddings | `""` |
| `IMAGE_DIR` | Ruta de imágenes WebP | `data/images/` |
| `MAX_UPLOAD_MB` | Tamaño máximo de subida | `""` |
| `CORS_ORIGINS` | Orígenes permitidos | `""` |
| `DEMO_CURRENCY` | Moneda de precios demo | `""` |
| `NEXT_PUBLIC_API_URL` | URL pública de la API | No aplica (frontend) |

## 7. Requisitos no funcionales

### 7.1 Rendimiento

- Búsqueda p95 ≤ 500 ms en local con ~12.000 vectores.
- p50 ≤ 150 ms.
- Cold start del modelo aceptable (< 10 s) y cacheado después.
- Imágenes servidas en WebP de 640 px, lazy loading.

### 7.2 Memoria

- CLIP ViT-B-32: ~350 MB en RAM.
- Qdrant con 12k vectores int8: pocos cientos de MB incluyendo HNSW y payload.
- VPS de demo recomendado: 2 GB de RAM.

### 7.3 Seguridad

- Validación de MIME real con Pillow, no solo `Content-Type`.
- Límite de tamaño de subida.
- Sin ejecución de archivos subidos.
- Sin secretos en el repositorio.
- CORS restringido al origen del frontend.
- Rate limiting como mejora futura.

### 7.4 Observabilidad

- `GET /api/health` con estado de Qdrant, modelo y conteo de puntos.
- Logs estructurados con request ID y latencia.
- Benchmark reproducible con `benchmark.py`.

### 7.5 Accesibilidad

- WCAG 2.1 AA como objetivo.
- Contraste, foco visible, navegación por teclado y textos alternativos.

## 8. Despliegue

Topología de demo:

```mermaid
flowchart LR
    U[Usuario] --> V[Vercel: Next.js]
    V -->|HTTPS| A[VPS: Flask + gunicorn]
    A --> Q[(Qdrant)]
    A --> I[(Imágenes WebP)]
```

- **Frontend:** Vercel.
- **API + Qdrant:** VPS pequeño con Docker Compose, o Qdrant Cloud + API en Fly.io/Render.
- **Imágenes:** volumen local del API o almacenamiento de objetos si se quiere separar.
- **CI:** GitHub Actions para lint, tests y build; el despliegue puede ser manual en el MVP.

Detalle en [Despliegue](DEPLOYMENT.md).

## 9. Trade-offs

| Trade-off | Decisión | Consecuencia |
|---|---|---|
| Calidad vs velocidad de embeddings | ViT-B-32 en CPU | Buen demo, menor precisión fina que ViT-L/14. |
| Imágenes locales vs hotlink | Descargar y redimensionar | Más control y velocidad; ocupa ~300 MB. |
| Híbrida vs solo densa | Híbrida para texto | Mejor recall de modelos exactos; más complejidad. |
| Qdrant vs Postgres | Qdrant | Menos operación y híbrida nativa; no hay SQL para analítica. |
| Precios demo | Generados y etiquetados | UI realista; requiere disclaimer claro. |
| Fuente de catálogo | StockX vía Packet | Marcas reales; API deprecated y sin licencia abierta. |
| Sin auth | MVP abierto | Menos fricción; no hay datos privados. |

## 10. Modos de fallo

| Fallo | Detección | Respuesta |
|---|---|---|
| Qdrant no disponible | Health check | 503 con mensaje claro; reintentos en el cliente. |
| Modelo no carga | Health check / logs | 503; revisar memoria y dependencias. |
| Imagen corrupta | Pillow lanza excepción | 422 con mensaje de imagen inválida. |
| Colección vacía | Conteo en health | 503 con instrucción de ejecutar la ingesta. |
| Búsqueda sin resultados | Respuesta vacía | Estado vacío con acciones sugeridas. |

## 11. Enlaces

- [Producto](PRODUCT.md)
- [Datos](DATA.md)
- [Búsqueda](SEARCH.md)
- [API](API.md)
- [Calidad](QUALITY.md)
- [Despliegue](DEPLOYMENT.md)
