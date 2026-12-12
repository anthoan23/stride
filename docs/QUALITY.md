# Calidad

- **Estado:** planificación
- **Última actualización:** 2026-12-12

## 1. Objetivo

Que el proyecto sea confiable, reproducible y fácil de revisar: tests útiles, datos verificables, API estable, UI accesible y un benchmark honesto.

## 2. Pirámide de pruebas

### 2.1 Tests unitarios

- Normalización de metadatos: colores, categorías, género, material.
- Generación determinista de IDs y precios demo.
- Schemas Pydantic: campos requeridos, límites y errores.
- Construcción de filtros de Qdrant.
- Utilidades de imágenes (conversión a RGB, resize, WebP).
- Funciones de composición del quiz (texto + filtros).

Herramientas: `pytest`, `pytest-cov`.

### 2.2 Tests de integración

- API Flask con Flask test client.
- Qdrant de prueba: contenedor efímero o colección temporal.
- Flujo texto → resultados.
- Flujo imagen → resultados.
- Producto → similares.
- Facetas con y sin filtros.
- Errores: query vacía, imagen corrupta, ID inexistente, Qdrant caído (mock).

Herramientas: `pytest`, `testcontainers` o un Qdrant local levantado por el CI.

### 2.3 Tests de datos

Script `scripts/check_dataset.py`:

- [ ] IDs únicos.
- [ ] Campos obligatorios no nulos.
- [ ] Categorías y colores dentro del conjunto canónico.
- [ ] Imágenes abribles y con dimensiones mínimas.
- [ ] Precios dentro de rango.
- [ ] Distribución de categorías razonable.
- [ ] Muestra aleatoria de 50 filas para revisión manual.

Se ejecutan después de la ingesta y antes de indexar.

### 2.4 Tests end-to-end (opcional)

- Playwright para los tres flujos principales: texto, foto y quiz.
- Se pueden dejar para después del MVP; el costo de mantenimiento es mayor.

## 3. Evaluación de búsqueda

La evaluación es parte de la calidad, no un extra:

- 30 queries con predicados de atributos.
- Precision@10 y MRR@10.
- Comparación dense-only vs híbrida.
- Latencias p50/p95.
- Prueba opcional de imágenes aumentadas.

Se documenta en el README y se ejecuta con `scripts/benchmark.py`. Un cambio en el modelo, en los filtros o en la ingesta debe volver a correr el benchmark.

## 4. CI

Pipeline propuesto en GitHub Actions:

```text
backend:
  - ruff check
  - ruff format --check
  - pytest

frontend:
  - eslint
  - tsc --noEmit
  - next build

docs:
  - verificación de enlaces internos (opcional)
```

Reglas:

- El CI no descarga el dataset ni ejecuta la ingesta.
- Los tests de integración usan un Qdrant efímero o mocks.
- El build del frontend no requiere la API en vivo.
- Secrets solo en GitHub Secrets; nunca en el repo.

## 5. Convenciones de código

- **Python:** PEP 8, tipos en funciones públicas, `ruff` para lint y formato.
- **TypeScript:** estricto, sin `any` innecesario, componentes pequeños.
- **Commits:** Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).
- **Ramas:** `main` estable; ramas cortas por feature.
- **PRs:** descripción, capturas si toca UI y checklist.

## 6. Seguridad

### 6.1 Checklist

- [ ] Validación de MIME real con Pillow.
- [ ] Límite de tamaño de subida (8 MB).
- [ ] Límite de dimensiones de imagen.
- [ ] No se ejecutan archivos subidos.
- [ ] No se guardan imágenes de consulta.
- [ ] CORS restringido.
- [ ] Secretos fuera del repo.
- [ ] Dependencias revisadas (`pip-audit`, `npm audit`).
- [ ] Rate limiting en producción (mejora futura).
- [ ] Errores sin stack traces en producción.

### 6.2 Datos

- Sin datos personales.
- Sin cuentas de usuario.
- `session_id` anónimo y no persistente más allá de la demo.
- La analítica no guarda imágenes ni textos sensibles.

## 7. Accesibilidad

Checklist WCAG 2.1 AA:

- [ ] Contraste de texto ≥ 4.5:1.
- [ ] Foco visible en todos los interactivos.
- [ ] Navegación por teclado completa.
- [ ] `alt` descriptivo en imágenes de producto.
- [ ] Labels asociados a inputs.
- [ ] Mensajes de error anunciados.
- [ ] No depender solo del color.
- [ ] `prefers-reduced-motion` respetado.
- [ ] Objetivos táctiles ≥ 44 × 44 px.
- [ ] Prueba con lector de pantalla en los flujos principales.

## 8. Performance

Presupuestos:

| Métrica | Objetivo |
|---|---|
| LCP en home (4G) | < 2,5 s |
| CLS | < 0,1 |
| API p95 (texto) | < 500 ms |
| API p95 (imagen) | < 800 ms |
| Peso de imagen de card | < 80 KB WebP |
| JS inicial de home | < 200 KB gzip |

Acciones:

- `next/image` con tamaños correctos.
- Imágenes de 640 px, no originales.
- Lazy loading.
- Cache de imágenes.
- Evitar librerías grandes para componentes simples.
- Medir con Lighthouse antes del deploy.

## 9. Observabilidad

- Logs estructurados en JSON (request ID, ruta, latencia, status).
- `GET /api/health` con Qdrant, modelo y conteo.
- Métricas básicas en logs: búsquedas, zero-results, latencias.
- En producción, integración opcional con Sentry o similar.
- No loggear imágenes ni contenido binario.

## 10. Revisión de release

Antes de publicar la demo:

- [ ] `docker compose up` funciona desde cero.
- [ ] La ingesta se puede repetir.
- [ ] Los tests pasan.
- [ ] El benchmark está actualizado.
- [ ] La UI funciona en móvil y desktop.
- [ ] La atribución y el disclaimer son visibles.
- [ ] No hay secretos en el repo.
- [ ] El README tiene URL de demo o GIF.
- [ ] `CHANGELOG.md` actualizado.

## 11. Deuda técnica aceptada

- Sin auth en el MVP.
- Sin tests E2E al inicio.
- Precios demo en lugar de datos reales.
- Analítica en SQLite, no en un warehouse.
- Un solo worker de gunicorn.

Cada una está documentada en [DECISIONS.md](DECISIONS.md) y tiene una ruta de evolución.

## 12. Enlaces

- [Arquitectura](ARCHITECTURE.md)
- [Búsqueda](SEARCH.md)
- [Despliegue](DEPLOYMENT.md)
- [Roadmap](ROADMAP.md)
