# Datos

- **Estado:** planificación
- **Última actualización:** 2026-12-11
- **Fuente:** Amazon Berkeley Objects (ABO)
- **Licencia:** CC BY 4.0

## 1. Resumen

Stride usa el subconjunto de calzado de **Amazon Berkeley Objects (ABO)**: listings reales de Amazon con título, marca, modelo, color, material, estilo e imágenes de catálogo con fondo blanco. Es un dataset abierto, con licencia CC BY 4.0, y encaja mejor que las alternativas para un demo público de búsqueda visual.

El objetivo de la ingesta es pasar de **~16.800 listings de calzado** a un catálogo limpio de **~12.000 productos** con imagen principal, título en inglés y atributos normalizados.

## 2. Por qué ABO

| Dataset | Tamaño | Imágenes | Metadatos | Licencia | Veredicto |
|---|---|---|---|---|---|
| **ABO** | 147.702 listings; 16.856 de calzado | Catálogo real, originales de alta resolución; versión small de 256 px | Marca, modelo, color, material, estilo, descripción | CC BY 4.0 | **Elegido** |
| Zappos50K | 50.025 imágenes | 136 × 102 px | Categoría, subcategoría, material, género, tacón | Solo uso no comercial | Descartado: baja resolución y licencia restrictiva |
| Fashion Product Images (Myntra) | ~44.000 productos; 5.000 zapatos en el subconjunto de HF | 540 px en el subconjunto | Descripciones ricas, sin campos estructurados | Sin licencia clara en el mirror | Descartado: riesgo legal y datos sin estructurar |
| Unsplash Lite | ~25.000 fotos | Alta resolución | Captions, autor | Unsplash License | Descartado: no hay catálogo ni atributos de producto |

## 3. Números verificados

Comprobaciones realizadas directamente sobre `abo-listings.tar` y `images.csv.gz` el **11 de diciembre de 2026**:

### 3.1 Listings

| Métrica | Valor |
|---|---|
| Listings totales en ABO | 147.702 |
| Listings de calzado (sin inserts) | **16.856** |
| `SHOES` | 12.965 |
| `BOOT` | 2.009 |
| `SANDAL` | 1.845 |
| `TECHNICAL_SPORT_SHOE` | 37 |
| Con `main_image_id` | 16.855 |
| Con al menos un `item_name` en inglés | **~12.181** |

### 3.2 Cobertura de metadatos (conjunto de calzado)

| Campo | Cobertura |
|---|---|
| `brand` | 100 % |
| `model_name` | ~68 % |
| `color` | ~82 % |
| `material` | ~24 % |
| `style` | ~90 % |
| `product_description` | ~1,5 % |

La descripción es escasa; el título, la marca, el modelo, el color y el estilo son la base de la búsqueda textual.

### 3.3 Distribución por dominio

| Dominio | Listings de calzado |
|---|---|
| amazon.in | 4.957 |
| amazon.ca | 2.506 |
| amazon.com | 2.091 |
| amazon.fr | 1.025 |
| amazon.co.uk | 1.013 |
| amazon.it | 963 |
| amazon.com.mx | 954 |
| amazon.es | 892 |
| amazon.de | 809 |
| amazon.com.au | 622 |
| amazon.nl | 476 |
| amazon.ae | 402 |
| Otros | ~1.100 |

El catálogo es multilingüe; por eso el filtro principal es "título en inglés". No se pierde la diversidad de marcas, pero se evita una UI con títulos en hindi, francés o alemán.

### 3.4 Imágenes

- **Originales:** alta resolución (por ejemplo, 978 × 1891, 1669 × 2083).
- **Small:** lado mayor de 256 px, archivo de 3 GB.
- **Metadatos:** `images.csv.gz` relaciona `image_id`, `height`, `width` y `path`.
- **Acceso:** las imágenes originales y small están disponibles por URL en S3. Para el proyecto se descargarán solo las imágenes principales de los productos seleccionados y se redimensionarán a **640 px WebP**.

## 4. Licencia y atribución

ABO se publica bajo **Creative Commons Attribution 4.0 International (CC BY 4.0)**.

Obligaciones:

- Dar crédito a **Amazon.com** por los datos e imágenes.
- Enlazar la licencia.
- Indicar si se hicieron cambios (redimensionado, recorte, normalización).
- No sugerir que Amazon respalda el proyecto.

El crédito completo, autores y cita académica están en [ATTRIBUTION.md](../ATTRIBUTION.md). El footer de la app incluirá un enlace a esa página.

## 5. Estrategia de descarga

No se descarga el archivo de imágenes originales completo (110 GB). El pipeline descarga solo lo necesario:

1. **Listings:** `archives/abo-listings.tar` (83 MB).
2. **Metadatos de imágenes:** `images/metadata/images.csv.gz` (ligero).
3. **Imágenes principales:** para cada producto filtrado, resolver `main_image_id` → `path` y descargar `images/original/<path>`.
4. **Fallback:** si la original falla, usar `images/small/<path>` (256 px).
5. **Procesamiento:** redimensionar a 640 px en el lado mayor, convertir a WebP calidad 80 y guardar en `data/images/`.
6. **Limpieza:** no se conservan los originales; solo el WebP final.

Ventajas:

- Menos de 1 GB de almacenamiento para ~12.000 imágenes.
- Sin descargar 110 GB.
- Reproducible con un script.
- Si una URL cambia, el fallback y los reintentos evitan romper toda la ingesta.

## 6. Filtrado

Un listing entra al catálogo si cumple:

- [x] `product_type` contiene `SHOES`, `BOOT`, `SANDAL` o `TECHNICAL_SPORT_SHOE`.
- [x] Tiene `main_image_id`.
- [x] Tiene al menos un `item_name` con `language_tag` que empieza por `en`.
- [x] No es un duplicado de `item_id` ya procesado.
- [x] La imagen se descarga y se puede abrir con Pillow.

Los listings que fallan se registran en `data/quarantine.csv` con el motivo, para auditoría.

## 7. Normalización

### 7.1 Título

- Elegir el `item_name` `en_US` o `en_GB`.
- Si hay varios, preferir `en_US`.
- Limpiar espacios repetidos y caracteres de control.
- Conservar el título original para mostrar, pero generar un `title_clean` sin la talla final si se detecta un patrón como `, 10` o `-10`.

### 7.2 Marca y modelo

- `brand`: valor en inglés; si no existe, el primer valor disponible.
- `model_name`: valor en inglés; si no existe, `null`.
- Muchos títulos ya incluyen marca y modelo; no se duplican en la UI.

### 7.3 Color

Normalizar a una paleta canónica:

```text
black, white, brown, tan, beige, grey, blue, navy, red, burgundy,
green, olive, pink, purple, yellow, orange, gold, silver, multicolor, other
```

Reglas:

1. Usar el color en inglés si existe.
2. Si no, mapear desde el título con un diccionario de sinónimos.
3. Si hay varios colores, elegir el primero y guardar `colors_all` como lista.
4. Si no se puede determinar, `other` (no se excluye el producto).
5. Unificar mayúsculas y variantes (`Black`, `BLACK`, `negro` → `black`).

### 7.4 Categoría

Derivar una categoría de producto a partir de `product_type`, `style` y palabras del título:

| Categoría | Señales |
|---|---|
| `sneakers` | sneaker, running, tennis, sport, trainer |
| `boots` | boot, chelsea, chukka, ankle boot |
| `sandals` | sandal, flip-flop, slide, espadrille |
| `formal` | oxford, derby, brogue, monk, dress shoe |
| `loafers` | loafer, moccasin, slip-on formal |
| `heels` | heel, pump, stiletto, block heel |
| `flats` | flat, ballet, ballerina |
| `slippers` | slipper, mule, house shoe |
| `other` | sin señal suficiente |

Se guarda también la categoría original (`SHOES`, `BOOT`, `SANDAL`) para trazabilidad.

### 7.5 Género

Se detecta en el título:

- `women`, `woman`, `womens`, `women's`, `ladies` → `women`
- `men`, `man`, `mens`, `men's` → `men`
- `girls`, `boys`, `kids`, `children` → `kids`
- Sin señal → `unknown`

No se infiere género por la imagen; sería un sesgo innecesario para el MVP.

### 7.6 Material

Normalizar a:

```text
leather, suede, mesh, canvas, synthetic, textile, rubber, other, unknown
```

Se usa el campo `material` en inglés; si falta, se busca en el título ("leather", "mesh", "suede", "canvas", "PU", "synthetic").

### 7.7 Precio demo

ABO no incluye precios. Para que la UI se sienta como una tienda, se genera un precio determinista y **claramente etiquetado como demostración**.

Fórmula propuesta:

```text
base = rango_por_categoria
variación = hash(item_id) % 20 - 10
precio = clamp(base_medio + variación, min, max)
```

Rangos orientativos (USD):

| Categoría | Rango |
|---|---|
| sneakers | 49 – 149 |
| boots | 69 – 199 |
| sandals | 29 – 99 |
| formal | 79 – 219 |
| loafers | 59 – 179 |
| heels | 49 – 159 |
| flats | 39 – 119 |
| slippers | 19 – 59 |
| other | 39 – 129 |

Reglas:

- El precio es estable para el mismo `item_id`.
- Se guarda `price_demo` y `currency`.
- La UI muestra "Precio de demostración" en el footer y en la ficha.
- El README aclara que no son ofertas reales.

### 7.8 Texto para BM25

Se construye un campo `search_text` concatenado:

```text
title + brand + model_name + color + material + style + category + gender
```

Se indexa como vector disperso `bm25` de Qdrant. No se incluye el precio ni rutas de imagen.

## 8. Esquema de salida

`data/products.parquet`:

| Campo | Tipo | Ejemplo | Fuente |
|---|---|---|---|
| `id` | string | `uuid5(item_id)` | Generado |
| `item_id` | string | `B075X4QMX3` | ABO |
| `title` | string | `Amazon Essentials Women's Ballet Flat` | `item_name` |
| `title_clean` | string | `Amazon Essentials Women's Ballet Flat` | Normalizado |
| `brand` | string | `Amazon Essentials` | `brand` |
| `model_name` | string \| null | `Knit Ballet Flat` | `model_name` |
| `category` | string | `flats` | Derivado |
| `product_type` | string | `SHOES` | ABO |
| `color` | string | `beige` | Normalizado |
| `colors_all` | list[string] | `["beige", "white"]` | Normalizado |
| `material` | string | `leather` | Normalizado |
| `style` | string \| null | `Knit Ballet Flat` | `style` |
| `gender` | string | `women` | Derivado |
| `price_demo` | float | `59.0` | Generado |
| `currency` | string | `USD` | Config |
| `image_path` | string | `images/xxxx.webp` | Pipeline |
| `image_width` | int | `640` | Pipeline |
| `image_height` | int | `640` | Pipeline |
| `search_text` | string | `...` | Concatenado |
| `source_domain` | string | `amazon.com` | ABO |
| `source_url` | string \| null | `https://...` | ABO (opcional) |

## 9. Controles de calidad

Antes de indexar:

- [ ] `id` único; sin duplicados de `item_id`.
- [ ] ≥ 95 % con `title`, `brand`, `category`, `image_path`.
- [ ] Colores dentro de la paleta canónica.
- [ ] Categorías dentro del conjunto definido.
- [ ] Imágenes abribles, con ancho/alto ≥ 200 px.
- [ ] Precio dentro del rango de su categoría.
- [ ] `search_text` no vacío.
- [ ] Distribución de categorías revisada (sin una categoría dominante al 90 %).
- [ ] Muestra manual de 50 productos para revisar títulos y atributos.

## 10. Reproducibilidad

- Guardar la fecha de descarga y el número de versión del dataset.
- Cachear listings y embeddings para no repetir trabajo.
- Usar IDs deterministas (`uuid5`) para que la reingesta sea idempotente.
- Documentar los comandos exactos en el README final.
- No versionar datos; sí versionar los scripts y los resultados agregados de evaluación.

## 11. Ética y privacidad

- No hay datos personales de clientes.
- Las imágenes son de producto, no de personas.
- Los precios demo se etiquetan para no confundir.
- La atribución a Amazon y a los autores de ABO es obligatoria.
- Las marcas se muestran con fines de demostración; no se afirma afiliación.

## 12. Enlaces

- [ABO dataset](https://amazon-berkeley-objects.s3.amazonaws.com/index.html)
- [Licencia CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- [Atribución](../ATTRIBUTION.md)
- [Búsqueda](SEARCH.md)
- [Arquitectura](ARCHITECTURE.md)
