# API

- **Estado:** scaffold parcial (home y `/api/health`)
- **Última actualización:** 2026-12-12
- **Base URL:** `http://localhost:8000/api` en desarrollo
- **Formato:** JSON UTF-8
- **Autenticación:** ninguna en el MVP

## 1. Convenciones

- Todos los endpoints viven bajo `/api`.
- Las respuestas exitosas usan JSON con `items`, `total`, `took_ms` y metadatos del modo de búsqueda.
- Los errores usan un envelope estable:

```json
{
  "error": {
    "code": "INVALID_QUERY",
    "message": "La búsqueda no puede estar vacía.",
    "request_id": "req_01J..."
  }
}
```

- Los límites de resultados se validan: `limit` entre 1 y 50, por defecto 24.
- La paginación del MVP es por `limit`; el catálogo es pequeño y no requiere cursor.
- Las fechas, si aparecen, van en ISO 8601.
- Los precios se expresan en la moneda configurada (`DEMO_CURRENCY`, por defecto `USD`) y son de demostración.

## 2. Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/api/health` | Estado del servicio. |
| `POST` | `/api/search/text` | Búsqueda híbrida por texto. |
| `POST` | `/api/search/image` | Búsqueda por imagen. |
| `GET` | `/api/products/{id}` | Ficha completa de un producto. |
| `GET` | `/api/products/{id}/similar` | Productos visualmente similares. |
| `GET` | `/api/facets` | Conteos para filtros. |
| `POST` | `/api/events` | Analítica de búsqueda y clics (opcional, fase 2). |

## 3. Salud

### `GET /api/health`

```json
{
  "status": "ok",
  "version": "0.1.0",
  "qdrant": {
    "status": "ok",
    "collection": "products",
    "points": 12181
  },
  "model": {
    "name": "sentence-transformers/clip-ViT-B-32",
    "dimension": 512,
    "loaded": true
  },
  "uptime_s": 3600
}
```

> **Scaffold actual:** `GET /api/health` devuelve `status`, `service`, `version` y `env`. Los bloques `qdrant` y `model` se añadirán cuando existan esas dependencias.

Códigos:

- `200` si Qdrant responde y la colección existe.
- `503` si Qdrant o el modelo no están disponibles.

## 4. Búsqueda por texto

### `POST /api/search/text`

Request:

```json
{
  "query": "botas chelsea negras",
  "limit": 24,
  "filters": {
    "categories": ["boots"],
    "colors": ["black"],
    "brands": [],
    "materials": [],
    "genders": [],
    "price": { "min": 50, "max": 150 }
  }
}
```

Campos:

| Campo | Tipo | Requerido | Reglas |
|---|---|---|---|
| `query` | string | Sí | 1–300 caracteres después de `trim`. |
| `limit` | int | No | 1–50, default 24. |
| `filters` | object | No | Ver sección de filtros. |

Response:

```json
{
  "query": "botas chelsea negras",
  "mode": "hybrid",
  "score_type": "rrf",
  "total": 37,
  "took_ms": 84,
  "items": [
    {
      "id": "7f2c...",
      "item_id": "B07XYZ1234",
      "title": "find. Women's Chelsea Boots",
      "brand": "find.",
      "model_name": "Chelsea",
      "category": "boots",
      "color": "black",
      "material": "leather",
      "gender": "women",
      "price_demo": 89.0,
      "currency": "USD",
      "image_url": "/media/images/58a57f2c.webp",
      "image_width": 640,
      "image_height": 640,
      "score": 0.0328,
      "badge": "high"
    }
  ],
  "facets": {
    "categories": [{ "value": "boots", "count": 37 }],
    "colors": [{ "value": "black", "count": 21 }],
    "brands": [{ "value": "find.", "count": 8 }],
    "materials": [{ "value": "leather", "count": 12 }]
  },
  "applied_filters": {
    "categories": ["boots"],
    "colors": ["black"]
  }
}
```

Notas:

- `score` es RRF y **no** debe presentarse como probabilidad.
- `badge` se calcula por posición relativa (`high`, `medium`, `low`) para la UI.
- `total` es el número de coincidencias devuelto por Qdrant; para conteos exactos se usará `count` si el rendimiento lo permite.
- `facets` se calculan sobre el conjunto filtrado.

## 5. Búsqueda por imagen

### `POST /api/search/image`

`Content-Type: multipart/form-data`

| Campo | Tipo | Requerido | Reglas |
|---|---|---|---|
| `file` | archivo | Sí | JPG, PNG o WebP; máximo 8 MB. |
| `limit` | int | No | 1–50, default 24. |
| `filters` | string JSON | No | Mismo esquema de filtros, serializado. |

Ejemplo con cURL:

```bash
curl -X POST http://localhost:8000/api/search/image \
  -F "file=@foto.jpg" \
  -F 'limit=24' \
  -F 'filters={"categories":["sneakers"]}'
```

Response:

```json
{
  "mode": "image",
  "score_type": "cosine",
  "total": 24,
  "took_ms": 62,
  "items": [
    {
      "id": "9a1b...",
      "title": "Men White Striped Anti Skid Sneakers",
      "brand": "CULT",
      "model_name": null,
      "category": "sneakers",
      "color": "white",
      "material": "mesh",
      "gender": "men",
      "price_demo": 69.0,
      "currency": "USD",
      "image_url": "/media/images/xxxx.webp",
      "score": 0.8731,
      "badge": "high"
    }
  ],
  "query_image": {
    "width": 1080,
    "height": 1350,
    "mime": "image/jpeg"
  },
  "facets": {}
}
```

Notas:

- `score` es similitud coseno en el rango [-1, 1]; en la práctica, los resultados relevantes suelen estar entre 0,6 y 0,95. La UI puede mostrar `score * 100` como "similitud aproximada".
- La imagen de consulta no se almacena; se procesa en memoria y se descarta.
- Si la imagen tiene un canal alfa, se compone sobre blanco antes de generar el embedding.

## 6. Producto

### `GET /api/products/{id}`

```json
{
  "id": "7f2c...",
  "item_id": "B07XYZ1234",
  "title": "find. Women's Chelsea Boots",
  "title_clean": "find. Women's Chelsea Boots",
  "brand": "find.",
  "model_name": "Chelsea",
  "category": "boots",
  "product_type": "BOOT",
  "color": "black",
  "colors_all": ["black"],
  "material": "leather",
  "style": "Chelsea Boots",
  "gender": "women",
  "price_demo": 89.0,
  "currency": "USD",
  "image_url": "/media/images/58a57f2c.webp",
  "image_width": 640,
  "image_height": 640,
  "source_domain": "amazon.com",
  "source_url": null,
  "attributes": [
    { "label": "Categoría", "value": "Botas" },
    { "label": "Color", "value": "Negro" },
    { "label": "Material", "value": "Cuero" },
    { "label": "Género", "value": "Mujer" }
  ]
}
```

Códigos:

- `200` encontrado.
- `404` `PRODUCT_NOT_FOUND`.

## 7. Similares

### `GET /api/products/{id}/similar?limit=12`

```json
{
  "source_id": "7f2c...",
  "mode": "similar",
  "score_type": "cosine",
  "total": 12,
  "took_ms": 48,
  "items": [
    {
      "id": "1c3d...",
      "title": "Women's Ankle Boots",
      "brand": "find.",
      "category": "boots",
      "color": "black",
      "image_url": "/media/images/xxxx.webp",
      "score": 0.9214,
      "badge": "high"
    }
  ]
}
```

Reglas:

- Excluye el producto de origen.
- `limit` entre 1 y 24, default 12.
- Filtros opcionales por categoría o color.

## 8. Facetas

### `GET /api/facets`

Query params opcionales:

- `q`: texto de búsqueda.
- `filters`: JSON serializado.
- `fields`: lista separada por comas (`categories,colors,brands,materials,genders`).

```json
{
  "categories": [
    { "value": "sneakers", "label": "Sneakers", "count": 4210 },
    { "value": "boots", "label": "Botas", "count": 1980 }
  ],
  "colors": [
    { "value": "black", "label": "Negro", "count": 3120 }
  ],
  "brands": [
    { "value": "find.", "label": "find.", "count": 320 }
  ],
  "materials": [
    { "value": "leather", "label": "Cuero", "count": 1450 }
  ],
  "genders": [
    { "value": "women", "label": "Mujer", "count": 5200 }
  ]
}
```

Los conteos corresponden al conjunto filtrado. Si un filtro deja un campo sin valores, se devuelve una lista vacía.

## 9. Analítica (fase 2)

### `POST /api/events`

```json
{
  "type": "search",
  "session_id": "anon_...",
  "payload": {
    "query": "botas negras",
    "mode": "text",
    "result_count": 37,
    "filters": { "colors": ["black"] }
  }
}
```

Tipos permitidos:

- `search`
- `search_zero_results`
- `result_clicked`
- `quiz_completed`
- `filter_applied`

Reglas:

- Sin datos personales.
- `session_id` es un identificador anónimo generado en el cliente.
- Persistencia en SQLite para la demo; no se usa para entrenar modelos.
- Endpoint opcional: el MVP funciona sin él.

## 10. Filtros

Esquema:

```json
{
  "categories": ["sneakers", "boots"],
  "colors": ["black", "white"],
  "brands": ["find."],
  "materials": ["leather"],
  "genders": ["women"],
  "price": { "min": 50, "max": 150 }
}
```

Reglas de validación:

- Arrays de strings, máximo 20 valores por campo.
- Valores normalizados en minúsculas y sin espacios sobrantes.
- `price.min` y `price.max` son números ≥ 0; si `min > max`, se devuelve 400.
- Valores fuera de las facetas conocidas se ignoran con un warning en la respuesta (`warnings`).

## 11. Errores

| HTTP | Código | Cuándo |
|---|---|---|
| 400 | `INVALID_QUERY` | Query vacía, demasiado larga o inválida. |
| 400 | `INVALID_FILTERS` | Filtros mal formados o rango inválido. |
| 404 | `PRODUCT_NOT_FOUND` | El ID no existe. |
| 413 | `FILE_TOO_LARGE` | La imagen supera 8 MB. |
| 415 | `UNSUPPORTED_MEDIA_TYPE` | El archivo no es JPG/PNG/WebP. |
| 422 | `UNPROCESSABLE_IMAGE` | Pillow no puede abrir la imagen o tiene dimensiones inválidas. |
| 429 | `RATE_LIMITED` | Límite de peticiones (futuro). |
| 500 | `INTERNAL_ERROR` | Error no controlado. |
| 503 | `QDRANT_UNAVAILABLE` | Qdrant no responde. |
| 503 | `MODEL_UNAVAILABLE` | CLIP no está cargado. |
| 503 | `EMPTY_COLLECTION` | La colección no tiene puntos. |

## 12. CORS y seguridad

- Orígenes permitidos: `CORS_ORIGINS` (por defecto `http://localhost:3000`).
- Métodos permitidos: `GET`, `POST`, `OPTIONS`.
- Cabeceras permitidas: `Content-Type`, `X-Request-Id`.
- No se aceptan credenciales en el MVP.
- Límite de subida configurable (8 MB por defecto).
- Validación real del archivo con Pillow, no solo del `Content-Type`.

## 13. Documentación OpenAPI

Flask simple no genera Swagger automáticamente. El MVP documenta la API en este archivo y con ejemplos `curl`.

Si se quiere Swagger sin cambiar la arquitectura, la opción recomendada es **Flask-Smorest** (Marshmallow + OpenAPI). Se evaluará después del MVP; no es un requisito.

## 14. Versionado

- La URL no lleva versión en el MVP (`/api`).
- Cambios incompatibles se documentarán en `CHANGELOG.md`.
- Cuando exista un cliente externo, se evaluará `/api/v1`.

## 15. Enlaces

- [Búsqueda](SEARCH.md)
- [Arquitectura](ARCHITECTURE.md)
- [Frontend](FRONTEND.md)
- [Calidad](QUALITY.md)
