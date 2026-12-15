# Roadmap

- **Estado:** en ejecución (scaffold y catálogo local listos)
- **Última actualización:** 2026-12-15
- **Duración objetivo:** 10 días de trabajo efectivo
- **Alcance:** MVP de demo para portafolio

## 1. Objetivo

Construir un buscador visual de calzado con tres modos de entrada (foto, texto y quiz), un catálogo real de ~12.000 productos, una API Flask, una UI Next.js en español y una evaluación reproducible que demuestre la calidad de la búsqueda.

> **Avance:** M0 completado. El scaffold del backend, el entorno virtual, Docker Compose y el catálogo local (metadatos, imágenes WebP y `products.parquet`) ya existen. Faltan los embeddings y la carga en Qdrant.

## 2. Milestones

```mermaid
gantt
    title Stride — 10 días
    dateFormat  YYYY-MM-DD
    axisFormat  %d
    section Datos
    Descarga Packet/StockX        :a1, 2026-12-15, 1d
    Ingesta completa + Qdrant    :a2, after a1, 1d
    section Backend
    API Flask + tests            :b1, after a2, 1d
    section Frontend
    Home y resultados            :c1, after b1, 1d
    Detalle y subida de foto     :c2, after c1, 1d
    Quiz y pulido                :c3, after c2, 1d
    section Calidad
    Evaluación + optimización    :d1, after c3, 1d
    Despliegue + README          :d2, after d1, 1d
    section Extra
    CI + analítica + buffer      :e1, after d2, 2d
```

> El diagrama usa fechas de ejemplo a partir del 15 de diciembre de 2026. El calendario real se ajustará al ritmo de trabajo.

| Milestone | Días | Entregable | Criterio de cierre |
|---|---|---|---|
| M0 — Documentación | Hecho | Docs completos y repo publicado. | README + 11 documentos + ADRs. |
| M1 — Datos | Hecho | Catálogo normalizado e imágenes. | 12.000 productos con imagen y atributos; manifiesto generado. |
| M2 — Índice | 2 | Colección Qdrant híbrida. | Búsqueda de prueba devuelve resultados coherentes. |
| M3 — API | 3 | Endpoints Flask + tests. | Texto, imagen, similares y facetas funcionando. |
| M4 — UI | 4–6 | Home, resultados, detalle, quiz. | Flujos completos en desktop y móvil. |
| M5 — Evaluación | 7 | Benchmark dense vs híbrida. | Tabla de métricas en el README. |
| M6 — Demo | 8 | Deploy + GIF + README final. | URL pública o GIF; `docker compose up` reproducible. |
| M7 — Extra | 9–10 | CI, analítica y margen. | Pipeline verde; analítica opcional. |

## 3. Plan día a día

### Día 1 — Datos

- [x] Scaffold del backend (`backend/`, app factory, health y “Hola mundo”).
- [x] Entorno virtual con Python 3.12 y `uv`.
- [ ] Scaffold del frontend (`frontend/`).
- [x] `docker-compose.yml` con API + Qdrant.
- [x] Dockerfile del backend con gunicorn y `requirements.txt`.
- [x] Descarga de metadatos de StockX vía Packet: 14.400 productos, cuotas y paginación por `rank` (pipeline temporal no versionado).
- [x] Filtro por marca y `product_type = "sneakers"`.
- [x] Normalización inicial y `products.parquet` con 12.000 productos.
- [x] Descarga y conversión de imágenes a WebP de 640 px.
- [ ] Primer cálculo de embeddings y cache.

**Cierre:** 12.000 productos con imagen y manifiesto; falta indexarlos.

### Día 2 — Catálogo completo

- [x] Descarga de metadatos de las 16 marcas (~14.400 productos).
- [x] Descarga de imágenes (con concurrencia limitada y reintentos).
- [x] Redimensionado a 640 px WebP.
- [x] Normalización de color, categoría, género y material.
- [x] Generación de precios demo deterministas.
- [ ] Embeddings completos (~12k).
- [ ] Upsert en Qdrant con IDs deterministas.
- [x] Verificación de conteos y muestra manual de 50 productos.

**Cierre:** colección `products` con ~12k puntos y payload completo.

### Día 3 — API Flask

- [ ] App factory, config y CORS.
- [ ] Schemas Pydantic.
- [ ] `POST /api/search/text` con híbrida + RRF.
- [ ] `POST /api/search/image`.
- [ ] `GET /api/products/{id}` y `/similar`.
- [ ] `GET /api/facets`.
- [ ] `GET /api/health`.
- [ ] Tests con Flask test client y Qdrant de prueba.
- [ ] Ejemplos `curl` en el README de API.

**Cierre:** todos los endpoints responden con datos reales y los tests pasan.

### Día 4 — Home y resultados

- [ ] Layout, header y footer.
- [ ] Hero + buscador con pestañas texto/foto.
- [ ] Grid de productos y card.
- [ ] Página de resultados con filtros.
- [ ] Estado en URL.
- [ ] Skeletons y empty state.

**Cierre:** se puede buscar por texto y filtrar desde la UI.

### Día 5 — Detalle y foto

- [ ] Ficha de producto.
- [ ] "Más como este".
- [ ] Dropzone funcional con vista previa y errores.
- [ ] Resultados por imagen.
- [ ] Responsive de las tres páginas.

**Cierre:** flujo completo foto → resultados → detalle → similares.

### Día 6 — Quiz y pulido

- [ ] Quiz de tres pasos con estado en URL.
- [ ] Composición de query + filtros.
- [ ] Animaciones y `prefers-reduced-motion`.
- [ ] Accesibilidad: foco, teclado, contraste.
- [ ] Revisión de copy.
- [ ] Ajustes visuales finales.

**Cierre:** los tres flujos se sienten coherentes y funcionan en móvil.

### Día 7 — Evaluación

- [ ] Set de 30 queries con predicados.
- [ ] Ejecutar `benchmark.py` contra el índice.
- [ ] Medir dense-only vs híbrida.
- [ ] Medir latencias p50/p95.
- [ ] Activar cuantización int8 y comparar.
- [ ] Documentar resultados y conclusiones.

**Cierre:** tabla de métricas y decisión justificada sobre la configuración final.

### Día 8 — Despliegue y README

- [ ] Dockerfile del backend con torch CPU.
- [ ] Build del frontend.
- [ ] Deploy del frontend en Vercel.
- [ ] Deploy de API + Qdrant en VPS o Qdrant Cloud.
- [ ] Variables de entorno de producción.
- [ ] GIF de 10 segundos.
- [ ] README final con arquitectura, métricas y demo.

**Cierre:** URL pública o GIF; el proyecto se puede ejecutar desde cero con la documentación.

### Días 9–10 — Extra y margen

- [ ] CI con ruff + pytest + eslint + tsc.
- [ ] Analítica opcional (SQLite + top queries + zero-results).
- [ ] Revisión de seguridad y accesibilidad.
- [ ] Buffer para imprevistos.
- [ ] Preparar bullets de CV y guion de entrevista.

**Cierre:** pipeline verde y proyecto listo para enseñar.

## 4. Dependencias

| Dependencia | Necesaria para | Riesgo |
|---|---|---|
| Catálogo local (`data/`) | Días 1–2 | Bajo; catálogo e imágenes ya generados y verificados. |
| Qdrant ≥ 1.15.3 | BM25 server-side | Medio; fijar versión en Compose. |
| CLIP en CPU | Días 1–2 | Medio; tiempo de embeddings. |
| Espacio en disco | Imágenes y caché | Bajo; ~500 MB para el catálogo final. |
| Vercel / VPS | Día 8 | Medio; se puede sustituir por GIF. |

## 5. Riesgos y contingencias

| Riesgo | Probabilidad | Impacto | Contingencia |
|---|---|---|---|
| Packet retira el endpoint KDB | Media | Alto | Catálogo local ya generado; documentar la fuente y migrar solo si hace falta ampliar |
| Créditos de Packet insuficientes | Baja | Medio | La descarga completa usa ~100 de 500; reanudar por marca |
| La descarga de imágenes tarda demasiado | Media | Medio | Reducir el catálogo o usar concurrencia limitada |
| Metadatos ruidosos tras normalizar | Alta | Medio | Aceptar `other`/`unknown`; no bloquear la ingesta |
| Qdrant BM25 no disponible en la versión elegida | Baja | Alto | Subir la versión o implementar BM25 en el backend |
| La búsqueda por foto no impresiona | Media | Alto | Probar prompts/umbral, usar imágenes de prueba más cercanas al catálogo |
| El deploy de la API falla | Media | Medio | README + GIF + ejecución local documentada |
| Falta de tiempo para el quiz | Baja | Bajo | El quiz es una capa de UI sobre la búsqueda de texto |

## 6. Definition of Done global

El MVP está terminado cuando:

- [ ] `docker compose up` levanta Qdrant y la API.
- [ ] La ingesta se puede reproducir desde `data/products.parquet` y `data/images/`.
- [ ] La UI permite buscar por texto, por foto y por quiz.
- [ ] Los filtros funcionan y se reflejan en la URL.
- [ ] La ficha y "más como este" funcionan.
- [ ] Los tests de backend pasan.
- [ ] El benchmark está documentado en el README.
- [ ] Hay una demo pública o un GIF representativo.
- [ ] La atribución y el disclaimer están visibles.
- [ ] No hay secretos ni datos versionados.

## 7. Backlog posterior

- Analítica de búsquedas con dashboard.
- Embeddings específicos de moda.
- Reranking del top-50.
- Búsqueda combinada foto + texto.
- Favoritos persistentes.
- Comparador de productos.
- Integración con Shopify/PIM.
- Versión en inglés.
- Tests E2E con Playwright.
- Rate limiting y observabilidad avanzada.

## 8. Enlaces

- [Producto](PRODUCT.md)
- [Arquitectura](ARCHITECTURE.md)
- [Datos](DATA.md)
- [Búsqueda](SEARCH.md)
- [Calidad](QUALITY.md)
- [Despliegue](DEPLOYMENT.md)
