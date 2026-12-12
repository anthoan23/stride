# Changelog

Todos los cambios relevantes de Stride se registran en este archivo.

El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/). El proyecto usa [versionado semántico](https://semver.org/lang/es/) desde la primera implementación.

## [No publicado]

### Añadido

- `.python-version` fija Python 3.12 para el backend, alineado con la documentación. El Python del sistema (3.15) no se modifica.
- Nada más todavía. La implementación comienza según el [Roadmap](docs/ROADMAP.md).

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
