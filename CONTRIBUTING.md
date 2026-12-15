# Contribución

Gracias por el interés en Stride. El repositorio tiene documentación y un scaffold inicial del backend; la implementación del buscador todavía no ha comenzado. Estas convenciones aplican desde el primer commit de código.

## 1. Antes de contribuir

- Lee el [README](README.md) y, según el área, [Producto](docs/PRODUCT.md), [Arquitectura](docs/ARCHITECTURE.md) o [Datos](docs/DATA.md).
- Revisa las decisiones cerradas en [DECISIONS.md](docs/DECISIONS.md). Si propones un cambio que las contradice, abre primero un issue.
- Para cambios grandes, abre un issue con contexto antes de escribir código.

## 2. Ramas

| Rama | Uso |
|---|---|
| `main` | Estable y desplegable. |
| `feat/<tema>` | Nueva funcionalidad. |
| `fix/<tema>` | Corrección de errores. |
| `docs/<tema>` | Solo documentación. |
| `chore/<tema>` | Infraestructura, dependencias, CI. |

Las ramas se mantienen cortas y se integran con squash merge.

## 3. Commits

Se usan [Conventional Commits](https://www.conventionalcommits.org/es/v1.0.0/):

```text
feat: agregar búsqueda por imagen
fix: corregir filtro de precio vacío
docs: detallar normalización de colores
test: cubrir facetas con filtros combinados
chore: actualizar Qdrant a 1.15.3
```

Reglas:

- Mensaje en español o inglés, consistente dentro del mismo cambio.
- Imperativo y en minúsculas después del prefijo.
- Un commit por cambio lógico.
- Referenciar issues cuando aplique (`closes #12`).

## 4. Pull requests

Checklist:

- [ ] El cambio está descrito y justificado.
- [ ] Los tests pasan (`make test` cuando exista).
- [ ] Lint y formato aplicados.
- [ ] La documentación afectada está actualizada.
- [ ] Si toca UI, incluye captura o GIF.
- [ ] No incluye secretos, datos ni imágenes versionadas.

## 5. Estilo de código

### Python (backend)

- Python 3.12, PEP 8.
- `ruff` para lint y formato.
- Tipos en funciones públicas.
- Funciones pequeñas; lógica de negocio separada de los handlers Flask.
- Errores de API con el envelope documentado en [API.md](docs/API.md).

### TypeScript (frontend)

- TypeScript estricto.
- Componentes de servidor por defecto; `use client` solo cuando se necesita.
- Sin `any` innecesario.
- Tailwind con los tokens del sistema de diseño de [FRONTEND.md](docs/FRONTEND.md).
- Copy centralizado en `lib/copy.ts`.

## 6. Tests

- Todo cambio de comportamiento lleva test.
- Los tests no descargan el dataset ni dependen de internet.
- Para Qdrant, usar contenedor efímero o mocks según el tipo de test.
- Los benchmarks se ejecutan aparte, no en CI.

Detalle en [Calidad](docs/QUALITY.md).

## 7. Documentación

- Los documentos van en español, con un resumen en inglés solo en el README.
- Un cambio de alcance, API, dataset o arquitectura debe actualizar el documento correspondiente y, si es una decisión estructural, añadir un ADR en [DECISIONS.md](docs/DECISIONS.md).
- Los enlaces internos deben funcionar.
- No se promete funcionalidad no implementada: el estado de cada documento debe ser honesto.

## 8. Datos y licencias

- No se versionan imágenes, embeddings ni el manifiesto completo.
- Cualquier uso de datos de StockX vía Packet mantiene la atribución de [ATTRIBUTION.md](ATTRIBUTION.md) y no redistribuye el catálogo.
- Los precios son de demostración; no se introducen precios reales sin una fuente y licencia compatibles.
- No se añaden datasets con licencia dudosa.

## 9. Seguridad

- No incluir claves, tokens ni `.env` reales.
- Reportar vulnerabilidades en privado al mantenedor, no en un issue público.
- Las contribuciones no deben ejecutar código de archivos subidos ni guardar imágenes de consulta.

## 10. Contacto

Abre un issue para dudas o propuestas. Para temas privados, contacta al mantenedor a través del perfil de GitHub.
