# API

- **Estado:** scaffold parcial (home y `/api/health`)
- **Última actualización:** 2026-12-15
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
    "points": 12000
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
      "id": "80287f3a-60b2-588e-998d-53712d64fbc0",
      "source_id": "e4535ba9-8afe-443c-964e-df5e8b91c96c",
      "sku": "22227001",
      "title": "Dr. Martens 2976 Smooth Leather Chelsea Boot Black",
      "brand": "Dr. Martens",
      "model": "Dr. Martens 2976 Smooth Leather Chelsea Boot",
      "category": "boots",
      "subcategory": "boots",
      "product_type": "sneakers",
      "color": "black",
      "colors_all": ["black"],
      "colorway": "Black",
      "material": "leather",
      "gender": "men",
      "release_year": null,
      "price_demo": 134.99,
      "currency": "USD",
      "image_url": "/media/images/80287f3a-60b2-588e-998d-53712d64fbc0.webp",
      "image_width": 640,
      "image_height": 458,
      "product_url": "https://stockx.com/dr-martens-2976-smooth-leather-chelsea-boot-black",
      "score": 0.0328,
      "badge": "high"
    }
  ],
  "facets": {
    "categories": [{ "value": "boots", "count": 37 }],
    "colors": [{ "value": "black", "count": 21 }],
    "brands": [{ "value": "Dr. Martens", "count": 8 }],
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
      "id": "2e98da9f-f9fb-55ba-ad4c-b3f9791da613",
      "source_id": "b5c56f04-a074-4d5c-8229-82e8179b318f",
      "sku": "BZ0057/B75806",
      "title": "adidas Samba OG Cloud White Core Black",
      "brand": "Adidas",
      "model": "adidas Samba OG",
      "category": "sneakers",
      "subcategory": "lifestyle",
      "product_type": "sneakers",
      "color": "white",
      "colors_all": ["white", "black"],
      "colorway": "Cloud White Core Black",
      "material": "suede",
      "gender": "men",
      "release_year": null,
      "price_demo": 206.99,
      "currency": "USD",
      "image_url": "/media/images/2e98da9f-f9fb-55ba-ad4c-b3f9791da613.webp",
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
  "id": "2da94fdd-ff83-5ede-bfb8-cad8b1eb9eec",
  "source": "packet_stockx",
  "source_id": "e175c189-cf87-4007-bc94-e5b919c4c75c",
  "sku": "DD1503-101",
  "slug": "nike-dunk-low-white-black-2021-w",
  "title": "Nike Dunk Low Retro White Black Panda (Women's)",
  "title_clean": "Nike Dunk Low Retro White Black Panda (Women's)",
  "brand": "Nike",
  "model": "Nike Dunk Low Retro",
  "category": "sneakers",
  "subcategory": "lifestyle",
  "product_type": "sneakers",
  "color": "white",
  "colors_all": ["white", "black"],
  "colorway": "White Black Panda (Women's)",
  "material": "leather",
  "release_year": 2021,
  "gender": "women",
  "price_demo": 106.99,
  "currency": "USD",
  "image_url": "/media/images/2da94fdd-ff83-5ede-bfb8-cad8b1eb9eec.webp",
  "image_width": 640,
  "image_height": 457,
  "product_url": "https://stockx.com/nike-dunk-low-white-black-2021-w",
  "attributes": [
    { "label": "Categoría", "value": "Sneakers" },
    { "label": "Color", "value": "Blanco" },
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
  "source_product_id": "80287f3a-60b2-588e-998d-53712d64fbc0",
  "mode": "similar",
  "score_type": "cosine",
  "total": 12,
  "took_ms": 48,
  "items": [
    {
      "id": "8e0facae-260a-517d-9925-96cbb22945b1",
      "sku": "TB010061-713 / TB110061-713 / TB1100617131-TB713 / TB0A5RNW-754",
      "title": "Timberland 6\" Premium Waterproof Boot Wheat",
      "brand": "Timberland",
      "category": "boots",
      "color": "brown",
      "image_url": "/media/images/8e0facae-260a-517d-9925-96cbb22945b1.webp",
      "score": 0.9214,
      "badge": "high"
    }
  ]
}
```

Reglas:

- `source_product_id` identifica el producto de origen y se excluye de los resultados.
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
    { "value": "sneakers", "label": "Sneakers", "count": 10162 },
    { "value": "boots", "label": "Botas", "count": 650 }
  ],
  "colors": [
    { "value": "black", "label": "Negro", "count": 2285 }
  ],
  "brands": [
    { "value": "Nike", "label": "Nike", "count": 2500 }
  ],
  "materials": [
    { "value": "leather", "label": "Cuero", "count": 1650 }
  ],
  "genders": [
    { "value": "women", "label": "Mujer", "count": 1870 }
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
  "brands": ["Nike"],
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
