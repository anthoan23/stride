# Frontend

- **Estado:** planificación
- **Última actualización:** 2026-12-12
- **Stack:** Next.js (App Router) + TypeScript + Tailwind CSS
- **Idioma:** español

## 1. Principios

1. **Parece una tienda, no un dashboard.** Producto primero, tecnología invisible.
2. **Buscar es lo primero.** El buscador ocupa el centro de la home.
3. **Tres caminos claros:** foto, texto y quiz. Sin menús escondidos.
4. **Resultados reconocibles:** imagen, marca, modelo y atributos en cada card.
5. **Rápido y accesible:** imágenes optimizadas, foco visible y navegación por teclado.
6. **Estado en la URL:** toda búsqueda se puede compartir y recargar.

## 2. Rutas

| Ruta | Página | Descripción |
|---|---|---|
| `/` | Home | Hero, buscador, quiz, categorías y selección. |
| `/buscar` | Resultados | Búsqueda por texto o foto con filtros. |
| `/producto/[id]` | Detalle | Ficha del producto y "más como este". |
| `/quiz` | Quiz | Tres pasos y redirección a resultados. |
| `/atribucion` | Créditos | Licencia, dataset y disclaimer de precios. |

Parámetros de URL para `/buscar`:

```text
q=botas+chelsea+negras
modo=texto|foto
categoria=boots,sneakers
color=black
marca=nike
material=leather
genero=women
precio_min=50
precio_max=150
orden=relevancia|precio_asc|precio_desc
```

## 3. Flujos

### 3.1 Buscar por foto

```mermaid
flowchart LR
    A[Home] --> B[Pestaña Foto]
    B --> C[Arrastrar o seleccionar imagen]
    C --> D[Vista previa]
    D --> E[Buscar]
    E --> F[Resultados con similitud]
    F --> G[Detalle]
    G --> H[Más como este]
```

### 3.2 Buscar por texto

```mermaid
flowchart LR
    A[Home] --> B[Escribir consulta]
    B --> C[Resultados]
    C --> D[Filtros]
    D --> C
    C --> E[Detalle]
```

### 3.3 Quiz

```mermaid
flowchart LR
    A[No sé qué busco] --> B[Ocasión]
    B --> C[Estilo]
    C --> D[Color]
    D --> E[Resultados con filtros]
    E --> F[Ajustar búsqueda]
```

## 4. Páginas

### 4.1 Home

Orden vertical:

1. **Header** con logo `STRIDE`, enlaces "Buscar", "Quiz" y un icono de bolsa deshabilitado (fuera de alcance).
2. **Hero** a dos columnas en desktop:
   - Izquierda: eyebrow "Búsqueda visual de calzado", H1 "Encuentra tu par.", subtítulo y buscador.
   - Derecha: collage editorial de 3 imágenes de producto.
3. **Buscador** con dos pestañas: "Por texto" y "Por foto".
4. **CTA del quiz:** "No sé qué busco" → `/quiz`.
5. **Categorías** en cards horizontales: Sneakers, Botas, Sandalias, Formal, Tacones.
6. **Selección Stride:** 8 productos destacados con card de producto.
7. **Cómo funciona:** 3 pasos (Sube una foto / Cuéntanos el estilo / Encuentra tu par).
8. **Footer** con atribución y disclaimer.

Comportamiento:

- Si el usuario envía texto, navega a `/buscar?q=...&modo=texto`.
- Si sube una foto, se muestra la vista previa y se navega a `/buscar?modo=foto` con la imagen en estado del cliente (no en la URL).
- La imagen no se persiste; si se recarga la página, se pierde.

### 4.2 Resultados

Layout desktop:

```text
┌─────────────────────────────────────────────────────┐
│ Header                                              │
├──────────────┬──────────────────────────────────────┤
│ Filtros      │ Resumen de búsqueda + orden          │
│ (240 px)     │ Chips de filtros activos              │
│              │ Grid de productos (3–4 columnas)      │
│              │ Cargar más                            │
└──────────────┴──────────────────────────────────────┘
```

Elementos:

- **Resumen:** "X resultados para «botas chelsea negras»" o "Resultados por imagen".
- **Modo:** indicador "Búsqueda por texto" / "Búsqueda por foto".
- **Filtros:** categoría, color, marca, material, género, precio.
- **Chips activos:** cada filtro se puede quitar individualmente.
- **Orden:** relevancia, precio ascendente, precio descendente.
- **Grid:** 2 columnas en móvil, 3 en tablet, 4 en desktop.
- **Cargar más:** botón al final; sin scroll infinito en el MVP.
- **Skeletons:** cards con imagen y líneas de texto.
- **Estado vacío:** mensaje, acciones y búsqueda por foto.

Mobile:

- Filtros en un drawer que se abre desde un botón fijo.
- Chips activos en scroll horizontal.
- Header compacto.

### 4.3 Detalle

Layout desktop a dos columnas:

- **Izquierda:** imagen principal grande sobre fondo papel; miniaturas si hay más de una imagen.
- **Derecha:**
  - Marca (eyebrow).
  - Título / modelo (H1).
  - Precio demo con etiqueta "Precio de demostración".
  - Atributos en una lista: categoría, color, material, género.
  - Botón principal "Consultar disponibilidad" (demo; abre un modal informativo, no hay checkout).
  - Botón secundario "Guardar" (corazón, estado local).
  - Nota de envío/devolución de demostración.
- **Debajo:** "Más como este" con 8–12 productos.

Reglas:

- El botón de volver conserva la búsqueda previa (`router.back()` o URL de retorno).
- Si el producto no existe, página 404 con enlace a la home.
- La imagen tiene `alt` descriptivo: marca + modelo + categoría.

### 4.4 Quiz

- Ruta `/quiz` con estado en la URL (`?paso=1&ocasion=fiesta...`) para poder compartir.
- Tres pasos con barra de progreso.
- Una opción por paso; botón "Siguiente" deshabilitado hasta elegir.
- Botón "Atrás" en los pasos 2 y 3.
- Al terminar, redirige a `/buscar` con la consulta y los filtros compuestos.
- Animación suave entre pasos; respeta `prefers-reduced-motion`.

Preguntas y opciones:

| Paso | Pregunta | Opciones |
|---|---|---|
| 1 | ¿Para qué lo necesitas? | Casual · Formal · Deporte · Fiesta |
| 2 | ¿Qué estilo te gusta? | Minimalista · Clásico · Streetwear · Atrevido |
| 3 | ¿Qué color prefieres? | Negro · Blanco · Marrón · Beige · Otro |

### 4.5 Atribución

Página estática con:

- Crédito a StockX como fuente del catálogo y a Packet como API.
- Aviso de que el catálogo se usa solo para la demo, sin redistribución.
- Explicación de los cambios realizados (redimensionado, normalización).
- Disclaimer de precios demo y no afiliación.

## 5. Sistema de diseño

### 5.1 Paleta

| Token | Valor | Uso |
|---|---|---|
| `cream` | `#F6F1E7` | Fondo principal. |
| `paper` | `#FFFDF8` | Cards, superficies. |
| `ink` | `#1B1815` | Texto principal. |
| `muted` | `#6E6459` | Texto secundario. |
| `line` | `#E4DACB` | Bordes y separadores. |
| `accent` | `#A44A24` | CTA, enlaces, foco. |
| `accent-soft` | `#F1DFD3` | Hover y fondos de badges. |
| `success` | `#2F6B4F` | Confirmaciones. |
| `error` | `#A02D2D` | Errores. |

### 5.2 Tipografía

- **Display:** Fraunces (Google Fonts, OFL). Títulos y precio.
- **Texto:** Inter (Google Fonts, OFL). Body, labels, botones.
- Escala: 12 / 14 / 16 / 18 / 24 / 32 / 48 / 64 px.
- Line-height: 1.5 en body, 1.1 en display.
- Tracking negativo suave en títulos grandes.

### 5.3 Espaciado y layout

- Escala: 4 / 8 / 12 / 16 / 24 / 32 / 48 / 64 / 96 px.
- Contenedor máximo: 1280 px.
- Grid: 12 columnas, gutter 24 px.
- Radios: 4 px (inputs), 12 px (cards), 24 px (hero), full (pills).
- Sombras: una sola, sutil (`0 8px 30px rgba(27,24,21,0.06)`).

### 5.4 Card de producto

```text
┌─────────────────────┐
│ [badge similitud]   │
│                     │
│      imagen         │  ← aspect-square, object-contain, fondo paper
│                     │
├─────────────────────┤
│ MARCA               │  ← uppercase 11px, muted
│ Modelo              │  ← 16px, ink
│ Negro · Cuero       │  ← 13px, muted
│ $89.00              │  ← 16px, display
│ Precio demo         │  ← 10px, muted
└─────────────────────┘
```

- Hover: elevación sutil y zoom de imagen 1.02.
- Badge de similitud solo en resultados de foto; en texto, "Relevancia alta/media".
- Las imágenes de StockX tienen fondo claro y uniforme; se muestran con padding y `object-contain` para que respiren.

### 5.5 Componentes

- `Header`
- `Footer`
- `SearchBar` con tabs texto/foto
- `PhotoDropzone`
- `ProductCard`
- `ProductGrid`
- `FilterSidebar` / `FilterDrawer`
- `FilterChips`
- `QuizStepper`
- `SimilarityBadge`
- `EmptyState`
- `SkeletonCard`
- `PriceTag`
- `AttributeList`
- `Pagination` / `LoadMore`

## 6. Copy en español

### 6.1 Home

- **Eyebrow:** Búsqueda visual de calzado
- **H1:** Encuentra tu par.
- **Subtítulo:** Súbenos una foto o descríbenos el estilo. Nosotros encontramos el modelo.
- **Placeholder texto:** Busca por modelo, marca o estilo...
- **Botón:** Buscar
- **Tab foto:** Buscar por foto
- **Dropzone:** Arrastra una foto aquí o haz clic para subirla.
- **Quiz CTA:** No sé qué busco
- **Sección categorías:** Explora por categoría
- **Sección selección:** Selección Stride
- **Cómo funciona:** Así funciona
  1. Sube una foto o describe el estilo.
  2. Filtra por color, marca o material.
  3. Encuentra tu par y descubre alternativas.

### 6.2 Resultados

- **Título:** Resultados para «{query}»
- **Conteo:** {n} productos
- **Filtros:** Filtros
- **Limpiar:** Limpiar todo
- **Orden:** Ordenar por
  - Relevancia
  - Precio: menor a mayor
  - Precio: mayor a menor
- **Chips:** Categoría: Botas · Color: Negro
- **Cargar más:** Ver más productos
- **Sin resultados:** No encontramos tu par.
- **Sin resultados, ayuda:** Prueba a quitar algún filtro, cambiar el color o buscar por foto.
- **Error:** Algo salió mal. Inténtalo de nuevo.

### 6.3 Detalle

- **Precio demo:** Precio de demostración
- **Botón:** Consultar disponibilidad
- **Secundario:** Guardar
- **Atributos:** Categoría, Color, Material, Género
- **Similares:** Más como este
- **Nota:** Este es un catálogo de demostración. Los precios no son reales.

### 6.4 Quiz

- **Intro:** Cuéntanos qué tienes en mente.
- **Paso 1:** ¿Para qué lo necesitas?
- **Paso 2:** ¿Qué estilo te gusta?
- **Paso 3:** ¿Qué color prefieres?
- **Botón:** Siguiente
- **Atrás:** Atrás
- **Final:** Ver mis resultados

### 6.5 Footer

- **Atribución:** Catálogo de StockX vía Packet. Demo sin afiliación.
- **Precios:** Precios de demostración. No son ofertas reales.
- **Afiliación:** Demo no afiliada a StockX, Packet ni a las marcas.
- **Enlaces:** Atribución · GitHub · Contacto

## 7. Estados

| Estado | UI |
|---|---|
| Cargando búsqueda | Skeletons de cards + texto "Buscando..." |
| Cargando más | Botón con spinner. |
| Sin resultados | Empty state con acciones. |
| Error de red | Mensaje + botón "Reintentar". |
| Imagen inválida | Mensaje inline en la dropzone. |
| Imagen demasiado grande | Mensaje con el límite de 8 MB. |
| Producto no encontrado | Página 404 con enlace a la home. |

## 8. Responsive

| Breakpoint | Comportamiento |
|---|---|
| `< 640 px` | 2 columnas, filtros en drawer, hero apilado. |
| `640–1024 px` | 3 columnas, hero a dos columnas. |
| `> 1024 px` | 4 columnas, sidebar de filtros fijo. |
| `> 1280 px` | Contenedor centrado, más aire. |

## 9. Accesibilidad

- Objetivo WCAG 2.1 AA.
- Contraste mínimo 4.5:1 en texto y 3:1 en componentes.
- Foco visible con anillo `accent`.
- Navegación completa por teclado, incluida la dropzone (input file accesible).
- `alt` descriptivo en imágenes de producto.
- No depender solo del color para estados.
- `prefers-reduced-motion` desactiva animaciones.
- Formularios con labels y mensajes de error asociados.
- Skip link al contenido principal.

## 10. Performance

- `next/image` con `sizes` adecuados y formatos AVIF/WebP.
- Imágenes de 640 px; no cargar originales.
- Lazy loading debajo del fold.
- Skeleton para evitar layout shift.
- Fuentes con `next/font` y `display: swap`.
- JS mínimo en la home; componentes cliente solo donde se necesitan.
- Objetivo LCP < 2,5 s en 4G.
- Cache de imágenes estáticas con `Cache-Control` largo.

## 11. Analítica

Eventos previstos (fase 2, sin datos personales):

| Evento | Cuándo | Datos |
|---|---|---|
| `search_submitted` | Al enviar una búsqueda. | modo, query, filtros, nº resultados. |
| `search_zero_results` | Búsqueda sin resultados. | modo, query, filtros. |
| `result_clicked` | Clic en una card. | id, posición, modo. |
| `quiz_completed` | Fin del quiz. | respuestas, query compuesta. |
| `filter_applied` | Cambio de filtro. | campo, valor. |

El `session_id` es anónimo y se guarda en `sessionStorage`.

## 12. SEO y metadatos

- Título: `Stride — Encuentra tu par`
- Descripción: `Buscador visual de calzado: sube una foto, describe un estilo o responde el quiz. Encuentra el modelo o la mejor alternativa.`
- Open Graph image con el hero y el claim.
- `robots` indexable en la demo.
- La página de atribución es enlazable y permanente.

## 13. Internacionalización

El MVP es solo en español, pero el copy se centraliza en un diccionario (`lib/copy.ts`) para facilitar una versión en inglés. No se usa una librería i18n en el MVP para mantener el alcance.

## 14. Enlaces

- [Producto](PRODUCT.md)
- [API](API.md)
- [Roadmap](ROADMAP.md)
- [Calidad](QUALITY.md)
