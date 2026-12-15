# Búsqueda

- **Estado:** planificación
- **Última actualización:** 2026-12-15
- **Objetivo:** encontrar el zapato correcto con una foto, una descripción o un estilo, y explicar por qué aparece.

## 1. Principios

1. **El catálogo manda:** la búsqueda se evalúa contra productos reales, no contra imágenes sueltas.
2. **Tres entradas, una salida:** foto, texto y quiz devuelven el mismo formato de resultado.
3. **Híbrida cuando aporta:** texto usa denso + BM25; imagen usa solo denso.
4. **Resultados explicables:** cada card muestra atributos, no solo una puntuación.
5. **Honestidad en el score:** no se presenta un score RRF como si fuera una probabilidad.

## 2. Embeddings

| Aspecto | Decisión |
|---|---|
| Modelo | `sentence-transformers/clip-ViT-B-32` |
| Dimensión | 512 |
| Distancia | Coseno |
| Normalización | Vectores L2-normalizados |
| Texto e imagen | Mismo modelo y mismo espacio |
| Runtime | CPU, batches de 64 en ingesta |
| Cache | Embeddings de catálogo en `.npy`; queries se calculan al vuelo |

CLIP permite comparar una foto con un texto como "botas chelsea negras" porque ambos se proyectan al mismo espacio. No se entrena nada; se usa un modelo preentrenado.

**Limitación:** CLIP ViT-B-32 captura estilo, color y forma general, pero no distingue detalles finos como la suela exacta de un modelo. Para el caso de uso ("no sé el nombre, tengo una foto o un estilo") es suficiente; la búsqueda textual por modelo cubre el caso exacto.

## 3. Colección de Qdrant

### 3.1 Configuración

```text
collection: products
vectors:
  clip:
    size: 512
    distance: Cosine
sparse_vectors:
  bm25:
    modifier: idf
quantization:
  scalar:
    type: int8
    always_ram: true
    rescore: true
```

- `clip`: vector denso de la imagen principal.
- `bm25`: vector disperso generado por Qdrant a partir de `search_text` con `Qdrant/bm25` (requiere Qdrant ≥ 1.15.3).
- `rescore: true`: Qdrant recupera con int8 y vuelve a puntuar los candidatos con los vectores originales.
- HNSW con parámetros por defecto para ~12k puntos; se ajustará si la evaluación lo pide.

### 3.2 Payload

```json
{
  "id": "2da94fdd-ff83-5ede-bfb8-cad8b1eb9eec",
  "source_id": "e175c189-cf87-4007-bc94-e5b919c4c75c",
  "sku": "DD1503-101",
  "title": "Nike Dunk Low Retro White Black Panda (Women's)",
  "brand": "Nike",
  "model": "Nike Dunk Low Retro",
  "category": "sneakers",
  "subcategory": "lifestyle",
  "color": "white",
  "colors_all": ["white", "black"],
  "colorway": "White Black Panda (Women's)",
  "material": "leather",
  "gender": "women",
  "release_year": 2021,
  "price_demo": 106.99,
  "currency": "USD",
  "image_path": "images/2da94fdd-ff83-5ede-bfb8-cad8b1eb9eec.webp",
  "image_width": 640,
  "image_height": 457,
  "product_url": "https://stockx.com/nike-dunk-low-white-black-2021-w"
}
```

### 3.3 Índices de payload

| Campo | Tipo de índice | Uso |
|---|---|---|
| `category` | keyword | Filtro y facetas |
| `brand` | keyword | Filtro y facetas |
| `color` | keyword | Filtro y facetas |
| `material` | keyword | Filtro y facetas |
| `gender` | keyword | Filtro |
| `subcategory` | keyword | Filtro secundario |
| `release_year` | integer | Filtro secundario y ranking |
| `price_demo` | float / range | Filtro por rango |

Los índices se crean en la inicialización de la colección para que los filtros no hagan un scan completo.

## 4. Modos de búsqueda

### 4.1 Texto — híbrida con RRF

Pipeline:

1. Recibir `query`, `filters` y `limit`.
2. Generar el embedding CLIP del texto.
3. Construir el filtro de Qdrant.
4. Ejecutar dos prefetch:
   - Denso: `clip`, `limit=100`.
   - Disperso: `bm25` con `models.Document(text=query, model="Qdrant/bm25")`, `limit=100`.
5. Fusionar con Reciprocal Rank Fusion (`k=60`).
6. Devolver los primeros `limit` resultados con payload.

```text
score_rrf(d) = Σ 1 / (k + rank_i(d))
```

**Por qué k=60:** es el valor habitual de RRF y suaviza la contribución de los primeros puestos. Qdrant usa un default distinto (k=2), así que se fija explícitamente.

**Filtros:** se aplican tanto a cada prefetch como a la consulta final. Si un filtro deja pocos candidatos, se relajan las restricciones de UI, no las del backend.

**Cuándo usar híbrida:**

- Consultas con nombre de modelo o marca → BM25 aporta precisión.
- Consultas descriptivas → denso aporta recall.
- Consultas mixtas ("botas chelsea negras") → ambos se complementan.

### 4.2 Imagen — densa

Pipeline:

1. Validar el archivo con Pillow (MIME real, dimensiones, modo de color).
2. Convertir a RGB.
3. Generar el embedding CLIP de la imagen.
4. Buscar `clip` con filtros y `limit`.
5. Excluir el producto de origen si la imagen pertenece al catálogo (para "similares").
6. Devolver resultados con similitud coseno.

No hay BM25 porque no existe texto de consulta. Si el usuario añade una descripción junto a la foto (mejora futura), se podría combinar.

### 4.3 Similares

- `GET /api/products/{id}/similar`.
- Recupera el vector del punto por ID.
- Busca los vecinos más cercanos con `clip`.
- Excluye el propio punto.
- Aplica filtros opcionales (misma categoría, mismo color).
- Devuelve 8-12 resultados.

### 4.4 Quiz de estilo

El quiz compone una consulta de texto y filtros:

| Respuesta | Efecto |
|---|---|
| Ocasión: Casual | texto "casual" |
| Ocasión: Formal | texto "formal elegante" |
| Ocasión: Deporte | texto "running deportivo" |
| Ocasión: Fiesta | texto "elegante de fiesta" |
| Estilo: Minimalista | texto "minimalista" |
| Estilo: Clásico | texto "clásico" |
| Estilo: Streetwear | texto "streetwear" |
| Estilo: Atrevido | texto "atrevido" |
| Color: Negro | filtro `color=black` |

El backend no necesita un endpoint de quiz; el frontend llama a `/api/search/text` con la consulta compuesta. La URL guarda las respuestas para que el resultado sea compartible.

## 5. Filtros

Estructura conceptual:

```json
{
  "categories": ["boots"],
  "colors": ["black"],
  "brands": ["Nike"],
  "materials": ["leather"],
  "genders": ["women"],
  "price": { "min": 50, "max": 150 }
}
```

Reglas:

- Los valores dentro de un mismo campo se combinan con **OR** (`match any`).
- Los campos distintos se combinan con **AND**.
- `price` usa `range` sobre `price_demo`.
- Los filtros vacíos se ignoran.
- Los valores desconocidos se validan contra las facetas y se descartan con un warning, no rompen la búsqueda.

## 6. Facetas

`GET /api/facets` devuelve conteos por categoría, color, marca, material y género.

- Si Qdrant expone la API de facetas para la versión fijada, se usa.
- Si no, se calculan con una consulta de payload o se cachean desde el manifiesto.
- Las facetas se calculan para el conjunto filtrado actual, no para todo el catálogo.
- Los conteos se muestran en la UI para evitar filtros que llevan a cero resultados.

## 7. Presentación del score

| Modo | Score | Presentación |
|---|---|---|
| Imagen / similares | Similitud coseno (0–1) | Porcentaje de similitud visual, con nota de que es aproximado. |
| Texto híbrido | RRF (sin escala absoluta) | Etiqueta "relevancia" o ranking; **no** mostrar como porcentaje. |
| Texto denso-only (benchmark) | Coseno | Solo para evaluación interna. |

Este detalle evita prometer una precisión que el score fusionado no tiene. En la UI, para texto, se puede mostrar un badge "Coincidencia alta/media" calculado por posición relativa dentro del resultado, no por el valor RRF crudo.

## 8. Evaluación

### 8.1 Set de consultas

30 consultas anotadas manualmente con predicados de atributos:

| Tipo | Ejemplo | Ground truth |
|---|---|---|
| Categoría + color | "botas chelsea negras" | category=boots, color=black |
| Estilo | "sneakers blancas minimalistas" | category=sneakers, color=white |
| Ocasión | "zapatos formales marrones" | category=formal, color=brown |
| Material | "sandalias de cuero" | category=sandals, material=leather |
| Modelo exacto | "ASICS GEL-33" | title/model contiene "GEL-33" |

### 8.2 Métricas

- **Precision@10 por atributos:** proporción de los 10 primeros resultados que cumplen todos los predicados de la query. Es más informativa que Recall@10 cuando una query amplia tiene cientos de productos válidos.
- **MRR@10:** para queries de modelo exacto, el recíproco del rango del primer resultado correcto.
- **Mejora de híbrida vs dense-only:** misma set de queries, dos configuraciones, misma latencia medida.
- **Latencia p50/p95:** 100 repeticiones por modo, con caché de modelo caliente.
- **Cobertura:** porcentaje del catálogo indexado.
- **Tamaño del índice y RAM:** antes y después de int8.
- **Imagen aumentada (opcional):** 50 imágenes del catálogo con crop/rotación/JPEG; medir top-1 recuperando el producto original. Es una prueba objetiva de robustez, no de estilo.

### 8.3 Proceso

1. Generar `data/benchmark/queries.json` con queries y predicados.
2. Ejecutar `benchmark.py` contra el índice.
3. Guardar resultados en `data/benchmark/results.csv`.
4. Comparar dense-only vs híbrida.
5. Documentar la tabla final en el README.

Los resultados deben ser reproducibles: misma versión de modelo, misma colección y mismo set de queries.

## 9. Rendimiento

Objetivos locales:

- p50 ≤ 150 ms, p95 ≤ 500 ms para texto híbrido con ~12k puntos.
- p50 ≤ 100 ms para imagen.
- Cold start del modelo aceptable; el primer request puede tardar más.
- La ingesta de embeddings es offline y no afecta la latencia de la API.

Optimizaciones si hace falta:

- Cache de embeddings de queries frecuentes (con cuidado de invalidación).
- `limit` de prefetch ajustado (100 → 50).
- Cuantización int8 con rescore.
- Índices de payload para todos los filtros usados.
- Servir imágenes desde disco o CDN, nunca desde Qdrant.

## 10. Modos de fallo

| Situación | Comportamiento |
|---|---|
| Query vacía | 400 `INVALID_QUERY`. |
| Query muy larga | Truncar a 300 caracteres y avisar. |
| Imagen corrupta | 422 `UNPROCESSABLE_IMAGE`. |
| Sin resultados | 200 con `items: []` y `suggestions` para la UI. |
| Filtro desconocido | Ignorar con warning; no romper. |
| Qdrant caído | 503 `QDRANT_UNAVAILABLE`. |
| Modelo no disponible | 503 `MODEL_UNAVAILABLE`. |

## 11. Mejoras futuras

- Modelo de embeddings específico de moda (fashion-specific CLIP/SigLIP).
- Reranking con un modelo multimodal sobre el top-50.
- Expansión de consultas con sinónimos y atributos.
- Búsqueda combinada foto + texto.
- Embeddings de múltiples imágenes por producto.
- Personalización por historial (fuera del MVP).
- Aprendizaje de clics para reordenar (fuera del MVP).

## 12. Enlaces

- [Datos](DATA.md)
- [API](API.md)
- [Arquitectura](ARCHITECTURE.md)
- [Calidad](QUALITY.md)
- [Roadmap](ROADMAP.md)
