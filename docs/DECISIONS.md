# Decisiones

Registro de decisiones de arquitectura (ADR) de Stride. Cada decisión incluye contexto, alternativas y consecuencias.

---

## ADR-001 — Documentación primero

- **Fecha:** 2026-12-11
- **Estado:** aceptada

### Contexto

El proyecto nace como una pieza de portafolio y debe demostrar criterio, no solo código. Cambiar de enfoque a mitad de la implementación (de buscador genérico a zapatería) mostró el riesgo de empezar sin decisiones cerradas.

### Decisión

Publicar la documentación completa antes de escribir código: problema, alcance, dataset, arquitectura, API, UX, evaluación y roadmap.

### Consecuencias

- La implementación arranca con decisiones explícitas y menos retrabajo.
- El repositorio se entiende aunque el código aún no exista.
- Hay que mantener la documentación sincronizada cuando cambie el alcance.

### Alternativas

- Empezar por un prototipo y documentar al final: más rápido, pero más riesgo de inconsistencia.

---

## ADR-002 — Nombre Stride

- **Fecha:** 2026-12-11
- **Estado:** aceptada

### Contexto

Se buscaba un nombre corto, pronunciable en español e inglés, relacionado con zapatos y movimiento, y que no chocara con frameworks o herramientas conocidas.

### Decisión

Usar **Stride** como nombre del proyecto, carpeta y repo.

### Consecuencias

- Fácil de recordar y de escribir en una URL.
- No incluye la tecnología en el nombre, pero la descripción del repo la aclara.
- El tagline "Encuentra tu par" aporta contexto en la UI.

### Alternativas descartadas

- `solematch`: más literal, pero menos elegante.
- `kickscout`: más streetwear, menos versátil.
- `lenscape`: genérico y menos orientado a calzado.

---

## ADR-003 — Flask en lugar de FastAPI

- **Fecha:** 2026-12-12
- **Estado:** aceptada

### Contexto

El proyecto necesitaba una API pequeña, con validación de requests y despliegue sencillo. FastAPI ofrecía Swagger automático; Flask era la preferencia explícita del proyecto.

### Decisión

Usar **Flask 3** con app factory, blueprints y Pydantic v2 para validación. Producción con gunicorn (`1 worker`, varios hilos).

### Consecuencias

- Se pierde la documentación OpenAPI automática; la API se documenta en Markdown y `curl`.
- Un solo worker evita cargar CLIP varias veces en RAM.
- La estructura por blueprints mantiene el proyecto ordenado.

### Alternativas

- FastAPI: mejor DX y Swagger, pero no era la preferencia.
- Flask-Smorest: Swagger automático, pero añade Marshmallow y complejidad.

---

## ADR-004 — Qdrant como base vectorial

- **Fecha:** 2026-12-11
- **Estado:** aceptada

### Contexto

Se necesitaba una base vectorial fácil de correr en Docker, con filtros por atributos y búsqueda híbrida densa + dispersa.

### Decisión

Usar **Qdrant** con una colección `products`, vectores nombrados `clip` y `bm25`, índices de payload y cuantización int8.

### Consecuencias

- Híbrida nativa con RRF y BM25 server-side.
- Filtros eficientes por categoría, color, marca, material y precio.
- Menos operación que un stack con Elasticsearch + vectores.
- No hay SQL para analítica; la analítica futura usará SQLite.

### Alternativas

- Chroma: más simple, pero menos capacidades de producción e híbrida.
- pgvector: cómodo si ya hay Postgres, pero menos específico para búsqueda vectorial.
- FAISS: rápido, pero sin payload/filtros ni operación integrada.

---

## ADR-005 — ABO como dataset

- **Fecha:** 2026-12-11
- **Estado:** reemplazada por ADR-014 (más abajo)

### Contexto

El caso de uso requiere imágenes de producto, metadatos (marca, modelo, color, material) y una licencia que permita un demo público.

### Decisión

Usar el subconjunto de calzado de **Amazon Berkeley Objects (ABO)**, filtrando títulos en inglés e imagen principal.

### Consecuencias

- ~12.200 productos utilizables con licencia CC BY 4.0.
- Imágenes de catálogo con fondo blanco, ideales para CLIP.
- Metadatos multilingües y ruidosos que requieren normalización.
- Obligación de atribución visible.

### Motivo de la sustitución

La auditoría de ABO mostró 16.819 listings de calzado, pero **ninguno de Nike ni Adidas** y solo unas 245 referencias de Puma. El requisito de marcas reconocibles no se podía cumplir.

### Alternativas descartadas

- Zappos50K: 136 × 102 px y solo uso no comercial.
- Myntra/Fashion Product Images: sin licencia clara y metadatos no estructurados.
- Unsplash: sin catálogo ni atributos de producto.

---

## ADR-006 — CLIP ViT-B-32

- **Fecha:** 2026-12-11
- **Estado:** aceptada

### Contexto

Se necesita un modelo que compare texto e imágenes, que corra en CPU y que sea suficientemente bueno para estilo, color y forma.

### Decisión

Usar `sentence-transformers/clip-ViT-B-32` (512 dimensiones, coseno, vectores normalizados).

### Consecuencias

- Ingesta viable en CPU para ~12k imágenes.
- Buena calidad para búsqueda por estilo; limitada para detalles finos.
- Se puede cambiar a un modelo específico de moda en el futuro sin cambiar la arquitectura.

### Alternativas

- CLIP ViT-L/14: mejor calidad, mucho más lento en CPU.
- SigLIP / fashion-specific CLIP: candidatos para una iteración futura.

---

## ADR-007 — Híbrida para texto, densa para imagen

- **Fecha:** 2026-12-12
- **Estado:** aceptada

### Contexto

Las consultas de texto mezclan intención semántica ("botas altas") con nombres exactos ("Chelsea", "Air Force 1"). Las consultas por imagen no tienen texto.

### Decisión

- **Texto:** prefetch denso + BM25, fusión RRF (`k=60`).
- **Imagen:** solo búsqueda densa.
- **Similares:** solo búsqueda densa.

### Consecuencias

- Mejor recall y precisión en texto que con un solo método.
- Más complejidad en la consulta y en la evaluación.
- La UI no presenta el score RRF como probabilidad.

### Alternativas

- Solo densa: más simple, peor para nombres de modelo.
- Solo BM25: no entiende sinónimos ni lenguaje natural.

---

## ADR-008 — UI en español

- **Fecha:** 2026-12-11
- **Estado:** aceptada

### Contexto

El proyecto se presenta en un contexto hispanohablante, pero también puede Mostrarse a reclutadores internacionales.

### Decisión

Interfaz y documentación en **español**, con un resumen en inglés en el README.

### Consecuencias

- Copy más natural para el mercado objetivo.
- El README incluye un `English summary` para reclutadores internacionales.
- El copy se centraliza para facilitar una versión en inglés.

### Alternativas

- Solo inglés: más internacional, menos cercano al mercado local.
- Bilingüe completo: más trabajo y más superficie de error.

---

## ADR-009 — Precios demo etiquetados

- **Fecha:** 2026-12-11
- **Estado:** aceptada

### Contexto

Un catálogo de demo necesita precios estables; una cotización de mercado cambia a diario y no representa una oferta de tienda. Inventar precios sin avisar sería engañoso.

### Decisión

Generar un `price_demo` determinista por `source_id`, con rangos por categoría, y etiquetarlo visiblemente como "Precio de demostración" en la ficha y el footer.

### Consecuencias

- La UI se siente como una tienda real.
- El README y la página de atribución aclaran que no son ofertas reales.
- El precio no afecta a la búsqueda; solo es un atributo de presentación y filtro.

### Alternativas

- Sin precios: más honesto, menos realista.
- Nivel de precio (€/€€/€€€): menos precisión falsa, pero menos útil para el filtro.

---

## ADR-010 — Monorepo

- **Fecha:** 2026-12-12
- **Estado:** aceptada

### Contexto

El proyecto tiene backend, frontend y documentación. Se quiere una sola historia de commits y un solo README.

### Decisión

Un monorepo con carpetas `backend/`, `frontend/`, `docs/` y `data/` (ignorado).

### Consecuencias

- Onboarding más simple y despliegue coordinado.
- El CI debe filtrar por rutas para no correr todo en cada cambio.
- El frontend se puede desplegar en Vercel apuntando a `frontend/`.

### Alternativas

- Repos separados: más aislamiento, más overhead para un proyecto de portafolio.

---

## ADR-011 — Imágenes locales redimensionadas

- **Fecha:** 2026-12-12
- **Estado:** aceptada

### Contexto

Las imágenes originales del catálogo son de alta resolución y el demo necesita imágenes rápidas y reproducibles.

### Decisión

Descargar solo las imágenes de los productos filtrados, redimensionarlas a 640 px en el lado mayor, convertirlas a WebP y servirlas localmente desde la API o un volumen.

### Consecuencias

- ~300 MB para ~12k imágenes, en lugar de conservar los originales.
- Dependencia del CDN de StockX durante la ingesta; se mitiga con reintentos y cuarentena.
- No se versionan las imágenes; se conservan en local con el catálogo.

### Alternativas

- Hotlink a S3: cero almacenamiento, pero URLs inestables y menos control.
- Descargar el archivo original completo: inviable por tamaño.

---

## ADR-012 — Sin autenticación en el MVP

- **Fecha:** 2026-12-12
- **Estado:** aceptada

### Contexto

El MVP es una demo pública de búsqueda. No hay datos privados ni acciones destructivas.

### Decisión

No implementar login ni cuentas. La analítica usa un `session_id` anónimo en el cliente.

### Consecuencias

- Menos fricción para probar la demo.
- No hay favoritos persistentes ni personalización.
- Si se añade un panel de administración, requerirá autenticación.

### Alternativas

- Login social: más scope y sin valor para el caso de búsqueda.
- API key: no aporta a una demo pública.

---

## ADR-013 — Analítica opcional en SQLite

- **Fecha:** 2026-12-12
- **Estado:** propuesta

### Contexto

El valor de negocio incluye entender qué busca la gente y qué no encuentra. Añadir analítica desde el día 1 distraería del core.

### Decisión

Dejar la analítica como fase 2: eventos anónimos en SQLite y una página de insights con top queries y zero-results.

### Consecuencias

- El MVP se mantiene enfocado.
- Si hay tiempo en los días 9–10, se añade sin tocar la arquitectura de búsqueda.
- No se usan datos personales.

### Alternativas

- Analítica desde el inicio: más valor de producto, más scope.
- Sin analítica: menos historia de negocio.

---

## ADR-014 — StockX vía Packet como fuente del catálogo

- **Fecha:** 2026-12-14
- **Estado:** aceptada; reemplaza a ADR-005
- **Relacionada con:** ADR-009, ADR-011

### Contexto

El requisito de producto pide ~12.000 zapatos de marcas reconocibles (Nike, Adidas, Puma, etc.). ABO no las tiene: 16.819 listings de calzado, cero de Nike y Adidas, y ~245 de Puma. Hace falta un catálogo real de sneakers.

StockX tiene el catálogo y Packet expone un endpoint compatible con KicksDB. La clave disponible (`pkt_...`) funciona en `api.pckt.sh` y devuelve `401` en `api.kicks.dev`, así que la integración se hace contra Packet.

### Decisión

Usar **StockX a través de Packet** como fuente de metadatos e imágenes:

- Endpoint `GET https://api.pckt.sh/v1/kdb/stockx/products`.
- Filtro por `brand` y `product_type = "sneakers"`.
- Paginación por bloques de `rank` para superar el límite de 1.000 resultados.
- 16 marcas con cuotas que suman 12.000 productos.
- Imágenes del CDN de StockX convertidas a WebP de 640 px.

### Consecuencias

- El catálogo cumple el requisito de marcas y se parece a una tienda real.
- La fuente no es abierta: uso de demo, atribución y sin redistribución.
- Packet marca el endpoint KDB como **deprecated**; es una dependencia frágil.
- El plan gratuito impone 500 créditos, 0,6 por petición y 1 req/s. La descarga completa costó ~100 créditos.
- `traits` y `variants` llegan vacíos en el plan gratuito: color, material y año se derivan de texto.
- Los precios de StockX no se usan; se mantienen precios demo deterministas (ADR-009).
- El pipeline temporal de descarga no se versiona: el repositorio conserva el catálogo (`data/products.parquet`) y las imágenes (`data/images/`) solo en local.

### Alternativas descartadas

- **ABO:** sin Nike ni Adidas.
- **KicksDB directo:** la clave pertenece a Packet y no autentica en `api.kicks.dev`.
- **Zappos50K / Myntra / Unsplash:** baja resolución, licencia dudosa o ausencia de catálogo.

---

## Enlaces

- [Producto](PRODUCT.md)
- [Arquitectura](ARCHITECTURE.md)
- [Datos](DATA.md)
- [Búsqueda](SEARCH.md)
- [Roadmap](ROADMAP.md)
