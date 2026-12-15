# Datos

- **Estado:** catálogo local generado; el pipeline de descarga no se conserva en el repositorio
- **Última actualización:** 2026-12-15
- **Fuente:** catálogo de StockX a través de Packet (`api.pckt.sh`)
- **Licencia:** sin licencia abierta; uso de demostración y sin redistribución

## 1. Resumen

Stride usa el catálogo de **StockX** como fuente de productos. La descarga se hace a través de **Packet**, que expone un endpoint compatible con KicksDB en `https://api.pckt.sh/v1/kdb/stockx/products`. El resultado es un catálogo de **12.000 zapatos de 16 marcas** con imagen principal, título en inglés y atributos normalizados.

El catálogo se eligió después de auditar Amazon Berkeley Objects (ABO): aunque ABO tiene 16.819 listings de calzado, **no incluye Nike ni Adidas** y solo tiene unas 245 referencias de Puma. Eso hacía imposible el requisito de marcas reconocibles. StockX sí tiene el catálogo real que necesita la demo.

> **Aviso:** Packet marca su endpoint compatible con KicksDB como **deprecated**. La fuente se usó para generar el catálogo; si se necesita ampliar, debe tratarse como una dependencia frágil. Ver la sección de riesgos.

## 2. Por qué StockX y no otro dataset

| Fuente | Tamaño | Marcas | Licencia | Veredicto |
|---|---|---|---|---|
| **StockX vía Packet** | >130.000 productos de calzado; ~12.000 seleccionados | Nike, Adidas, Jordan, New Balance, Puma, ASICS, Vans, Converse, etc. | Términos de StockX/Packet; uso de demo, sin redistribución | **Elegido** |
| Amazon Berkeley Objects (ABO) | 16.819 listings de calzado | Sin Nike ni Adidas; Puma ~245 | CC BY 4.0 | Descartado: no cumple el requisito de marcas |
| KicksDB directo | Catálogo similar | Similar | Comercial | Descartado: la clave `pkt_...` pertenece a Packet y devuelve `401` en `api.kicks.dev` |
| Zappos50K | 50.025 imágenes | Zapatería variada | Solo uso no comercial | Descartado: 136 × 102 px y licencia restrictiva |
| Myntra / Fashion Product Images | ~44.000 productos | Moda variada | Sin licencia clara | Descartado: riesgo legal y metadatos pobres |
| Unsplash | ~25.000 fotos | — | Unsplash License | Descartado: no es un catálogo de producto |

La auditoría de ABO se hizo sobre `abo-listings.tar` e `images.csv.gz` el 11 de diciembre de 2026. Los totales de StockX se midieron contra Packet el 14 de diciembre de 2026.

## 3. Cuotas por marca

El catálogo final tiene 12.000 productos. Para que no lo domine una sola marca, se asigna una cuota a cada una y se descarga un **12 % extra** como reserva para cubrir imágenes que fallen. La suma de cuotas es exactamente 12.000.

| Marca | Cuota final | Objetivo con reserva | Descargados |
|---|---:|---:|---:|
| Nike | 2.500 | 2.801 | 2.900 |
| Adidas | 1.800 | 2.017 | 2.100 |
| Jordan | 1.300 | 1.457 | 1.500 |
| New Balance | 1.100 | 1.233 | 1.300 |
| Puma | 900 | 1.009 | 1.100 |
| ASICS | 750 | 841 | 900 |
| Vans | 650 | 729 | 800 |
| Converse | 450 | 505 | 600 |
| Reebok | 450 | 505 | 600 |
| Timberland | 400 | 449 | 500 |
| Birkenstock | 350 | 393 | 400 |
| Crocs | 350 | 393 | 400 |
| Under Armour | 300 | 337 | 400 |
| On | 250 | 280 | 300 |
| Dr. Martens | 250 | 280 | 300 |
| UGG | 200 | 225 | 300 |
| **Total** | **12.000** | **13.454** | **14.400** |

La descarga real fue de **14.400 productos** porque cada bloque se pide en páginas de 100 y el último bloque de cada marca puede superar el objetivo. Los metadatos crudos ocuparon **77 MB** durante la generación. Todos los productos descargados se usaron como reserva: cuando una marca perdía fichas por imágenes placeholder o 404, se completaba su cuota con los siguientes productos de su propio JSONL. El catálogo final cumple **exactamente las 16 cuotas** (12.000 productos). Los JSONL crudos se eliminaron al cerrar el catálogo.

## 4. Acceso a Packet

### 4.1 Endpoint y autenticación

```http
GET https://api.pckt.sh/v1/kdb/stockx/products
Authorization: Bearer <clave-de-packet>
```

Parámetros principales:

| Parámetro | Uso |
|---|---|
| `limit` | Tamaño de página. Máximo 100. |
| `page` | Página dentro de la consulta. |
| `sort` | `rank` para ordenar por popularidad. |
| `filters` | Expresión con campos filtrables. |

Filtros verificados:

```text
brand = "Nike" AND product_type = "sneakers"
brand = "Nike" AND product_type = "sneakers" AND rank > 1000
```

Solo son filtrables `barcodes`, `brand`, `id`, `product_type`, `rank`, `sku`, `skus` y `slug`. `gender`, `release_date` y `category` **no** se pueden filtrar en la API.

### 4.2 Límites del plan gratuito

| Límite | Valor |
|---|---|
| Créditos mensuales | 500 |
| Coste por petición | 0,6 créditos |
| Ritmo | 1 petición/segundo |
| Resultados por consulta | 1.000 (10 páginas de 100) |
| Créditos usados en la descarga completa | 100,2 |
| Créditos restantes tras la descarga | 371,8 |

El cliente espacia las peticiones **1,15 s**, reintenta con backoff exponencial ante `429` o `5xx`, y se detiene ante `401`, `402`, `403` o `426`. El consumo se puede seguir con la cabecera `x-pckt-credits-remaining`.

### 4.3 Paginación por `rank`

Cada consulta filtrada devuelve como máximo 1.000 resultados, aunque se pidan más páginas. Para saltar ese límite, el crawler funciona por bloques:

1. Pide hasta 10 páginas de 100 con `rank` ascendente.
2. Guarda el mayor `rank` recibido.
3. Lanza una consulta nueva con `rank > último_rank`.
4. Repite hasta alcanzar el objetivo de la marca.

Así cada bloque reinicia el límite de 1.000 resultados. La descarga completa hizo **167 peticiones** en unos 4 minutos.

### 4.4 Reanudación

El pipeline temporal guardaba un JSONL por marca y podía reanudarse desde el mayor `rank`; esos archivos se eliminaron al cerrar el catálogo.

## 5. Estrategia de descarga

```mermaid
flowchart LR
    A[Packet: StockX] --> B[Filtrar por marca y sneakers]
    B --> C[Paginar por rank en bloques de 1.000]
    C --> D[JSONL por marca + manifiesto]
    D --> E[Normalizar y deduplicar]
    E --> F[Seleccionar reserva por marca]
    F --> G[Descargar imagen 800 px]
    G --> H[Convertir a WebP 640 px]
    H --> I[Seleccionar 12.000]
    I --> J[products.parquet]
```

La descarga y la normalización se hicieron con un pipeline temporal que **no se conserva en el repositorio**. Los pasos fueron:

1. **Metadatos:** descarga de las 16 marcas desde Packet y escritura de JSONL por marca.
2. **Normalización:** limpieza de títulos, derivación de atributos y descarte de filas incompletas.
3. **Candidatos:** orden por `rank` y uso de todos los productos descargados por marca como reserva.
4. **Imágenes:** descarga en paralelo, conversión a WebP y validación con Pillow. Los placeholders de StockX se rechazaron.
5. **Selección final:** cuotas por marca; si una marca no llegaba, se completaba con candidatos válidos de otras.
6. **Manifiesto:** escritura de `data/products.parquet`; los JSONL, la cuarentena y el informe de selección eran artefactos temporales y se eliminaron.

## 6. Filtrado y cuarentena

Un producto entra al catálogo si cumple:

- [x] Tiene `id`, `title`, `brand`, `image` y `slug`.
- [x] La marca está en la lista de cuotas.
- [x] El `product_type` es `sneakers`.
- [x] La imagen se descarga, se puede abrir con Pillow y mide al menos 200 px por lado.
- [x] No es un duplicado de `id`.

Motivos de cuarentena:

| Motivo | Cuándo ocurre |
|---|---|
| `missing_id` | La fila no trae `id`. |
| `missing_title` | El título queda vacío tras limpiar. |
| `missing_brand` | La marca no se puede normalizar. |
| `missing_image` | No hay URL de imagen. |
| `missing_slug` | No hay slug para construir la URL canónica. |
| `untrusted_image_host` | La URL no pertenece a `images.stockx.com`; los 226 casos son placeholders en `stockx-assets.imgix.net`. |
| `image_not_found` | El CDN responde 404. |
| `image_download_failed` | Se agotan los reintentos de red. |
| `image_too_small` | La imagen mide menos de 200 px o pesa menos de 1 KB. |
| `invalid_image` | Pillow no puede decodificarla. |
| `unsupported_image_format` | El formato no es JPEG, PNG ni WebP. |

Las filas descartadas se registraron en un CSV temporal de cuarentena, eliminado al cerrar el catálogo. Quedaron **293 filas**: 226 placeholders (`untrusted_image_host`), 66 imágenes no encontradas y 1 demasiado pequeña. El resto de candidatos se procesó correctamente: **14.107 imágenes válidas** para 12.000 productos seleccionados.

## 7. Normalización

### 7.1 Título, marca y modelo

- `title`: se desescapan entidades HTML, se eliminan etiquetas y se colapsan espacios.
- `title_clean`: el mismo título normalizado; StockX no incluye talla en el título.
- `brand`: se aplica un mapa de alias (`adidas` → `Adidas`, `asics` → `ASICS`, etc.).
- `model`: el campo `model` de StockX; si falta, se usa el título.

### 7.2 Color

El color se deriva de `secondary_title` (el colorway) y del título. Se usa una paleta canónica:

```text
black, white, grey, blue, red, green, brown, beige, pink,
purple, yellow, orange, silver, other
```

Reglas:

1. Se buscan primero apodos conocidos (`bred`, `panda`, `concord`, `chicago`, etc.).
2. Después se buscan colores en orden de aparición.
3. `color` es el primero; `colors_all` guarda hasta cinco.
4. `navy`, `teal` y `turquoise` se normalizan a `blue`; `burgundy`, `maroon`, `wine` e `infrared` a `red`; `tan`, `wheat`, `chestnut`, `coffee` y `chocolate` a `brown`; `cream`, `bone`, `latte` y `sand` a `beige`; `ivory` y `coconut` a `white`; `charcoal`, `anthracite` y `slate` a `grey`.
5. Si no hay coincidencia, `color = other`.

### 7.3 Categoría

StockX devuelve `product_type = "sneakers"` para todo el calzado. El subtipo real está en `categories` y `secondary_category`. Se recorre `categories` de atrás hacia delante, ignorando `shoes` y `sneakers`, y se mapea:

| Señal | Categoría |
|---|---|
| `boots`, `boot` | `boots` |
| `slides-and-sandals`, `sandals`, `flip-flops` | `sandals` |
| `clogs`, `mules` | `clogs` |
| `oxfords`, `derbies` | `formal` |
| `loafers` | `loafers` |
| `slippers` | `slippers` |
| `flats` | `flats` |
| `heels` | `heels` |
| `sneakers`, `lifestyle`, `running`, `basketball`, `skateboarding`, `training`, `tennis` | `sneakers` |
| Sin señal | `other` |

Se guardan `category` y `subcategory` (el token original normalizado) para trazabilidad.

### 7.4 Género

Se usa el campo `gender` de StockX y se normaliza:

- `men`, `man`, `male`, `mens` → `men`
- `women`, `woman`, `female`, `womens` → `women`
- `kids`, `kid`, `youth` → `kids`
- `unisex`, `unisex adult` → `unisex`
- Sin señal → `unisex`

### 7.5 Material

Se busca en el título y la descripción, en este orden:

```text
suede, leather, mesh, canvas, knit, synthetic, rubber, textile, unknown
```

`nubuck` cuenta como `suede`; `primeknit` y `flyknit` como `knit`; `PU`, `polyurethane`, `croslite`, `foam`, `EVA`, `Birkibuc` y `Birko-Flor` como `synthetic`; `fabric`, `wool`, `fleece` y `denim` como `textile`. Si no hay señal, `unknown`.

### 7.6 Año de lanzamiento

Se busca un año entre paréntesis en el título o el colorway (`Nike Dunk Low Retro White Black Panda (2021)`) y, si no, una frase del tipo `released in 2021` en la descripción. Si no se encuentra, `null`. No se inventa.

### 7.7 Descripción y texto de búsqueda

- `description`: texto limpio, máximo 4.000 caracteres.
- `search_text`: concatenación de título, marca, modelo, colorway, colores, material, categoría, subcategoría y género. Se indexa como BM25 en Qdrant.

### 7.8 Precio demo

StockX devuelve precios de mercado, pero Stride no los usa: cambian a diario y no son una oferta de tienda. En su lugar se genera un precio **determinista y sintético** a partir de `source_id` y la categoría.

```text
precio = min + hash(source_id) % (max - min + 1)
precio = precio + 0.99
```

| Categoría | Rango (USD) |
|---|---|
| `sneakers` | 79 – 249 |
| `boots` | 99 – 279 |
| `sandals` | 39 – 129 |
| `clogs` | 39 – 99 |
| `formal` | 99 – 279 |
| `loafers` | 79 – 199 |
| `slippers` | 29 – 79 |
| `flats` | 39 – 119 |
| `heels` | 49 – 159 |
| `other` | 59 – 179 |

El precio es estable para el mismo producto. Se guarda en `price_demo` con `currency = USD` y la UI lo etiqueta como **Precio de demostración**.

## 8. Imágenes

- **Origen:** `images.stockx.com`.
- **Descarga:** se reescribe la URL a `?w=800&fm=jpg&q=90`.
- **Formato final:** WebP.
- **Tamaño máximo:** 640 px en el lado mayor.
- **Calidad:** 82; si el archivo supera 160 KB, se baja a 75 y luego a 68.
- **Tamaño mínimo:** 200 px por lado.
- **Transparencia:** si la imagen tiene alfa, se compone sobre blanco.
- **Nombre:** `data/images/<uuid>.webp`, con UUID determinista.
- **Paralelismo:** 8 hilos por defecto; cada hilo reutiliza su sesión HTTP.
- **Reintentos:** 3, con backoff; se respeta `Retry-After`.
- **Host:** solo se descargan URLs de `images.stockx.com`.

Las imágenes no se versionan. Se conservan en `data/images/`; el pipeline de generación no se incluye en el repositorio.

Resultado de la última ejecución:

- **14.107 imágenes WebP** válidas en `data/images/` (285 MB), incluyendo la reserva no seleccionada.
- **12.000 imágenes** en el catálogo final: todas WebP, entre 214 px y 640 px de lado menor/mayor, 2,7–105,9 KB (media 18,6 KB).
- **293 descartes** durante la generación; ninguno afecta al catálogo seleccionado.

## 9. Esquema de `products.parquet`

| Campo | Tipo | Ejemplo | Origen |
|---|---|---|---|
| `id` | string | `5c2f...` | UUID5 de `stride:packet:<id>` |
| `source` | string | `packet_stockx` | Constante |
| `source_id` | string | `a1b2c3...` | `id` de StockX |
| `sku` | string | `DD1391-100` | `sku` |
| `slug` | string | `nike-dunk-low-retro-white-black-panda` | `slug` |
| `title` | string | `Nike Dunk Low Retro White Black Panda` | `title` |
| `title_clean` | string | igual que `title` | Normalizado |
| `brand` | string | `Nike` | `brand` |
| `model` | string | `Dunk Low` | `model` o título |
| `category` | string | `sneakers` | Derivado de `categories` |
| `subcategory` | string | `lifestyle` | Derivado |
| `product_type` | string | `sneakers` | `product_type` |
| `gender` | string | `men` | `gender` normalizado |
| `color` | string | `white` | Derivado del colorway |
| `colors_all` | list[string] | `["white", "black"]` | Derivado |
| `colorway` | string | `White/Black` | `secondary_title` |
| `material` | string | `leather` | Derivado |
| `release_year` | int16 \| null | `2021` | Título o descripción |
| `description` | string | `...` | `description` |
| `price_demo` | float64 | `129.99` | Generado |
| `currency` | string | `USD` | Constante |
| `image_path` | string | `images/5c2f....webp` | Pipeline |
| `image_width` | int16 | `640` | Pillow |
| `image_height` | int16 | `640` | Pillow |
| `image_bytes` | int32 | `28451` | Pipeline |
| `image_source_url` | string | `https://images.stockx.com/...` | `image` |
| `product_url` | string | `https://stockx.com/nike-dunk-low-retro-white-black-panda` | `slug` |
| `search_text` | string | `...` | Concatenado |
| `rank` | int32 | `12` | `rank` de StockX |
| `weekly_orders` | int32 | `0` | `weekly_orders` |
| `country_of_manufacture` | string | `""` | `country_of_manufacture` |
| `source_updated_at` | string | `2026-12-13T...` | `updated_at` |
| `fetched_at` | string | `2026-12-14T...` | Manifiesto |

Notas:

- `source_id` es el identificador de StockX; `id` es el UUID estable que usa Qdrant.
- `rank` es la posición de popularidad de StockX; menor es más popular. Se usa para ordenar y seleccionar.
- En el plan gratuito, `traits` y `variants` llegan vacíos. Por eso color, material y año se derivan de texto.
- `weekly_orders` y `country_of_manufacture` pueden venir vacíos; se conservan para no perder el esquema si el plan cambia.

## 10. Controles de calidad

Antes de indexar:

- [x] `id` único; sin duplicados de `source_id` (12.000/12.000).
- [x] 100 % con `title`, `brand`, `category`, `image_path` y `search_text`.
- [x] Colores dentro de la paleta canónica (14 valores, incluido `other`).
- [x] Categorías dentro del conjunto definido (9 categorías).
- [x] Imágenes WebP legibles, de al menos 200 px por lado y menos de 160 KB.
- [x] Precio dentro del rango de su categoría (29,99–279,99 USD; media 158,11).
- [x] Cuotas por marca exactas: 12.000 productos, 16 marcas.
- [x] Revisión visual de 64 imágenes (4 por marca).
- [x] Revisión manual de una muestra de 50 productos (título, categoría, color, material y género).
- [x] Verificación de calidad sobre `data/products.parquet` y las imágenes.

Resultado de la generación:

- **14.400** productos crudos, **14.400** normalizados, **14.400** candidatos, **12.000** seleccionados.
- **14.107** imágenes correctas; **293** fallos.
- **4,1 MiB** de Parquet; **285 MB** de imágenes.
- Distribución: 10.162 sneakers, 650 botas, 498 clogs, 352 sandalias, 146 slippers, 93 formal, 83 loafers, 13 flats y 3 heels.
- Género: 9.120 men, 1.870 women, 925 kids y 85 unisex.
- 6.743 productos sin año de lanzamiento (`null`); no se infiere.

Los artefactos temporales de la generación (JSONL crudos, cuarentena e informe de selección) se eliminaron al cerrar el catálogo.

## 11. Estado local

El repositorio no incluye el pipeline de descarga ni artefactos intermedios. Solo se conservan en local, ignorados por git:

- `data/images/`: **14.107 WebP** (285 MB).
- `data/products.parquet`: **12.000 productos × 33 columnas** (4,1 MiB).

No hace falta ninguna clave de Packet para ejecutar la demo. Para ampliar o regenerar el catálogo habría que recuperar un pipeline externo a partir de la fuente documentada; el catálogo local es el activo de la demo.

## 12. Licencia, atribución y ética

StockX y Packet **no publican este catálogo bajo una licencia abierta**. El uso previsto es una demo de portafolio, no un producto comercial ni una redistribución de datos.

- Los metadatos y las imágenes pertenecen a StockX y a sus respectivas marcas.
- No se redistribuye el catálogo completo ni se ofrece como dataset descargable.
- `data/` está ignorado por git; el repositorio no incluye el catálogo ni las imágenes.
- La demo muestra atribución a StockX y Packet y un aviso de no afiliación.
- Los precios son sintéticos y están etiquetados.
- Si un titular solicita la retirada de un producto o una imagen, se elimina.
- No se usan datos personales de clientes.

El detalle legal y los créditos están en [ATTRIBUTION.md](../ATTRIBUTION.md).

## 13. Riesgos y limitaciones

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Packet marca el endpoint KDB como deprecated | Alto si se necesita ampliar | El catálogo local ya está generado; documentar la fuente y migrar solo si hace falta |
| `traits` y `variants` vacíos en el plan gratuito | Medio: atributos incompletos | Color, material y año derivados de título/descripción |
| Imágenes 404 o demasiado pequeñas en futuras ampliaciones | Bajo | Reserva del 12 %, reintentos y cuarentena |
| Metadatos de StockX en inglés | Bajo | La UI traduce etiquetas, no los nombres de producto |
| Términos de uso de StockX | Alto si se redistribuye | Demo, atribución, sin descarga masiva y retirada a petición |

## 14. Enlaces

- [Packet](https://pckt.sh/)
- [StockX](https://stockx.com/)
- [Atribución](../ATTRIBUTION.md)
- [Arquitectura](ARCHITECTURE.md)
- [Búsqueda](SEARCH.md)
- [Roadmap](ROADMAP.md)
