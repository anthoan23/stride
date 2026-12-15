# Changelog

Todos los cambios relevantes de Stride se registran en este archivo.

El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/). El proyecto usa [versionado semántico](https://semver.org/lang/es/) desde la primera implementación.

## [No publicado]

### Añadido

- Scaffold del backend con Flask 3: app factory, blueprints de páginas y salud, y configuración por entorno.
- Página “Hola mundo” en `backend/app/templates/index.html` con estilos base.
- Endpoint `GET /api/health`.
- Entorno virtual gestionado por `uv` con Python 3.12.16 y `uv.lock`.
- Tests de humo con pytest para la home y el health check.
- Dockerfile del backend con gunicorn y usuario no root.
- `backend/requirements.txt` generado desde `uv.lock` para que Docker instale el runtime.
- `docker-compose.yml` con API y Qdrant v1.15.3.
- `Makefile` con atajos `api`, `test`, `lint`, `fmt`, `up`, `down`, `logs`, `build` y `requirements`.
- `.python-version` fija Python 3.12 para el backend, alineado con la documentación. El Python del sistema (3.15) no se modifica.
- `.env.example` con marcadores descriptivos; `.env` está ignorado por git.
- Carga automática de `.env` desde la raíz o desde `backend/` con `python-dotenv`, dando prioridad a las variables de entorno reales.
- Configuración cargada desde `.env` sin valores por defecto: las variables ausentes o con marcadores quedan como cadena vacía.
- `docker-compose.yml` exige `.env` y lo carga en el contenedor de la API.
- Configuración ampliada con `PORT`, `QDRANT_API_KEY`, `CLIP_MODEL`, `IMAGE_DIR`, `MAX_UPLOAD_MB`, `CORS_ORIGINS` y `DEMO_CURRENCY`.
- Tests de configuración para valores ausentes, vacíos, marcadores y enteros inválidos.
- Catálogo local de 12.000 productos de StockX vía Packet (16 marcas con cuotas exactas), con 14.107 imágenes WebP descargadas y convertidas, 293 filas descartadas durante la generación y precios demo deterministas.
- `data/products.parquet` con 33 columnas, IDs deterministas y precios demo; se conserva en local junto con `data/images/`.

### Cambiado

- ADR-005 (ABO) queda reemplazada por ADR-014: la fuente del catálogo pasa a StockX vía Packet porque ABO no tiene Nike ni Adidas.
- Documentación de datos, atribución, arquitectura, API, búsqueda, producto, frontend, roadmap y despliegue actualizada a StockX/Packet.
- `LICENSE` y `.gitignore` dejan de referirse a ABO.

### Eliminado

- Scripts temporales de descarga y normalización (`scripts/`) y grupo de dependencias `data`.
- Comandos `make data*` y variables de Packet en `.env.example`.
- Artefactos intermedios de la generación (`data/raw`, `data/quarantine.csv`, `data/selection_report.json` y `data/sample`) para conservar solo `data/images/` y `data/products.parquet` en local.

---

## [0.1.0] — 2026-12-12

Primera entrega: **documentación y planificación**. No incluye código, datos ni despliegue.

### Añadido

- `README.md` con problema, solución, stack, arquitectura, dataset, plan y avisos de demo.
- `docs/PRODUCT.md`: usuarios, user stories, alcance, no alcance y métricas.
- `docs/ARCHITECTURE.md`: componentes, flujos, stack, configuración y estructura prevista.
- `docs/DATA.md`: ABO, licencia, filtrado, normalización, esquema y pipeline.
- `docs/SEARCH.md`: CLIP, Qdrant, híbrida con RRF, filtros y evaluación.
- `docs/API.md`: contrato de endpoints, schemas, errores y CORS.
- `docs/FRONTEND.md`: rutas, UX, sistema de diseño, copy en español y accesibilidad.
- `docs/ROADMAP.md`: plan de 10 días, milestones, riesgos y definition of done.
- `docs/DECISIONS.md`: 13 ADRs con contexto, decisión y consecuencias.
- `docs/QUALITY.md`: estrategia de tests, CI, seguridad, accesibilidad y performance.
- `docs/DEPLOYMENT.md`: Docker, variables de entorno, topología y checklist de demo.
- `docs/GLOSSARY.md`: glosario de términos de búsqueda vectorial.
- `ATTRIBUTION.md`: créditos de ABO, licencias y declaración de cambios.
- `CONTRIBUTING.md`: ramas, commits, PRs y convenciones.
- `LICENSE`: MIT para código y documentación.
- `.gitignore`: reglas para el stack previsto y los datos.

### Decisiones destacadas

- Nombre **Stride**, tagline "Encuentra tu par".
- Flask 3 en lugar de FastAPI.
- Qdrant con búsqueda híbrida densa + BM25 y fusión RRF.
- CLIP ViT-B-32 como modelo de embeddings.
- Amazon Berkeley Objects como dataset de calzado.
- Precios sintéticos etiquetados como demostración.
- UI y documentación en español, con resumen en inglés en el README.

[No publicado]: https://github.com/anthoan23/stride/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/anthoan23/stride/releases/tag/v0.1.0
