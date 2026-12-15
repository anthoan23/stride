# Producto

- **Estado:** planificación
- **Última actualización:** 2026-12-11
- **Nombre:** Stride
- **Tagline:** Encuentra tu par.

## 1. Resumen ejecutivo

Stride es un buscador visual de calzado pensado para tiendas multimarca. Resuelve un problema concreto: el cliente que no sabe el nombre del modelo que busca. Puede tener una foto, recordar solo un estilo o saber la ocasión, pero no el vocabulario del catálogo.

La aplicación combina embeddings multimodales (CLIP) con una base vectorial (Qdrant) para buscar por imagen, por texto o mediante un quiz de estilo. Los resultados priorizan la similitud visual y semántica, y muestran los atributos que el cliente necesita para reconocer el producto: marca, modelo, color, material y categoría.

El proyecto es también una pieza de portafolio: demuestra ingesta de datos reales, limpieza de metadatos, búsqueda híbrida, evaluación con métricas, API, frontend y despliegue.

## 2. Problema

### 2.1 Situación actual

Una tienda de zapatos recibe clientes que:

- Llegan con una **captura de pantalla** o una foto de unos zapatos vistos en la calle, redes sociales o un escaparate.
- Recuerdan el **estilo** ("botas altas", "sneakers minimalistas", "tacón para boda") pero no la marca ni el modelo.
- Escriben en el buscador frases como "los tenis blancos que salen en el anuncio" y obtienen cero resultados.
- Dependen del personal, que tampoco conoce todo el catálogo de memoria.

### 2.2 Consecuencias

- **Ventas perdidas:** el cliente se frustra y busca en otra tienda.
- **Tiempo operativo:** el personal hace búsquedas manuales por WhatsApp, catálogo o fotos.
- **Mala experiencia:** un buscador que solo funciona con el nombre exacto del modelo.
- **Datos invisibles:** las búsquedas sin resultado revelan demanda que la tienda no está cubriendo.

### 2.3 Por qué las soluciones actuales no bastan

- La búsqueda por palabras clave no entiende sinónimos, colores aproximados ni lenguaje natural.
- Los filtros por categoría y color ayudan, pero requieren que el cliente sepa qué categoría elegir.
- Los buscadores visuales genéricos no están integrados con atributos de catálogo ni con la operación de la tienda.

## 3. Usuarios y jobs-to-be-done

### 3.1 Comprador

**Job:** "Quiero encontrar el zapato que vi o el que tengo en mente, sin saber cómo se llama."

Necesita:
- Subir una foto y ver resultados parecidos.
- Describir el estilo con lenguaje natural.
- Explorar por ocasión, color y estilo.
- Reconocer el producto por su marca, modelo y atributos.

### 3.2 Personal de tienda

**Job:** "Quiero encontrar rápido el producto que me describe un cliente para ayudarle a comprar."

Necesita:
- Buscar por foto o descripción desde el móvil.
- Ver atributos claros para confirmar el producto.
- Enseñar alternativas cercanas si el modelo exacto no está disponible.

### 3.3 Merchandiser (futuro)

**Job:** "Quiero saber qué busca la gente y qué no encuentra."

Necesita:
- Top de búsquedas.
- Búsquedas sin resultado.
- Productos más clicados desde búsqueda.
- Brechas de catálogo.

## 4. Propuesta de valor

> **Stride convierte una foto o una idea vaga en el modelo correcto — o en la mejor alternativa — con una experiencia de tienda.**

Diferenciadores:

- **Tres modos de búsqueda** que cubren el espectro entre "tengo la foto" y "no sé qué busco".
- **Resultados explicables:** no solo una imagen, sino los atributos que permiten reconocer el producto.
- **Caso de negocio real:** menos tiempo de atención, menos ventas perdidas y datos de demanda.
- **Demo visual:** ideal para enseñar en una entrevista o en el README.

## 5. User stories

### US-01 — Buscar por foto

**Como** comprador, **quiero** subir una foto de unos zapatos, **para** encontrar el modelo o alternativas parecidas.

Criterios de aceptación:

- [ ] Puedo arrastrar o seleccionar una imagen JPG/PNG/WebP de hasta 8 MB.
- [ ] Veo una vista previa antes de buscar.
- [ ] Recibo al menos 12 resultados ordenados por similitud.
- [ ] Cada resultado muestra imagen, marca, modelo, color y categoría.
- [ ] Si la imagen no es válida, recibo un mensaje claro y puedo intentarlo de nuevo.
- [ ] La búsqueda responde en menos de 1 segundo en el entorno de demo.

### US-02 — Buscar por texto

**Como** comprador, **quiero** describir el zapato con mis palabras, **para** encontrar productos sin conocer el nombre exacto.

Criterios de aceptación:

- [ ] Puedo escribir una consulta libre ("botas chelsea negras", "sneakers blancas minimalistas").
- [ ] Los resultados combinan similitud visual/semántica y coincidencia de texto.
- [ ] Puedo aplicar filtros de categoría, color, marca, material y precio.
- [ ] Veo cuántos resultados hay y qué filtros están activos.
- [ ] Si no hay resultados, la interfaz sugiere quitar filtros o probar otra búsqueda.

### US-03 — Descubrir por estilo

**Como** comprador que no sabe qué buscar, **quiero** responder un quiz corto, **para** recibir una selección de zapatos que encaje con la ocasión y el estilo que tengo en mente.

Criterios de aceptación:

- [ ] El quiz tiene tres pasos: ocasión, estilo y color.
- [ ] Puedo volver atrás y cambiar una respuesta.
- [ ] Al terminar, veo una búsqueda con los filtros aplicados y puedo editarla.
- [ ] El quiz funciona en móvil y en escritorio.
- [ ] El resultado se puede compartir por URL.

### US-04 — Filtrar resultados

**Como** comprador, **quiero** acotar los resultados, **para** encontrar más rápido lo que necesito.

Criterios de aceptación:

- [ ] Filtros disponibles: categoría, color, marca, material, género y precio.
- [ ] Los filtros muestran el número de productos disponibles.
- [ ] Puedo limpiar todos los filtros con un solo clic.
- [ ] Los filtros se reflejan en la URL.
- [ ] En móvil, los filtros se abren en un panel deslizante.

### US-05 — Ver detalle y alternativas

**Como** comprador, **quiero** ver la ficha de un producto y productos parecidos, **para** decidir con más información.

Criterios de aceptación:

- [ ] La ficha muestra imagen grande, marca, modelo, color, material, categoría y precio de demostración.
- [ ] Incluye una sección "Más como este" con al menos 8 productos.
- [ ] El botón de volver conserva la búsqueda y los filtros.
- [ ] La imagen tiene texto alternativo descriptivo.

### US-06 — Búsquedas sin resultado

**Como** comprador, **quiero** recibir una alternativa cuando no hay resultados, **para** no quedarme sin opciones.

Criterios de aceptación:

- [ ] Si no hay coincidencias, veo un estado vacío con una explicación.
- [ ] Se sugieren acciones: quitar filtros, probar otra categoría o buscar por foto.
- [ ] La búsqueda se registra como "sin resultado" para análisis futuro.

### US-07 — Experiencia móvil

**Como** comprador, **quiero** usar Stride desde el móvil, **para** buscar mientras estoy en la calle o en la tienda.

Criterios de aceptación:

- [ ] La home, los resultados y el detalle son responsive.
- [ ] La subida de foto funciona desde la cámara del móvil.
- [ ] Los objetivos táctiles tienen al menos 44 × 44 px.
- [ ] La navegación por teclado funciona en escritorio.

## 6. Alcance

### 6.1 MVP

- Ingesta de ~12.000 productos de StockX (vía Packet) con imagen principal y metadatos normalizados.
- Índice híbrido en Qdrant (CLIP + BM25).
- Búsqueda por texto con filtros.
- Búsqueda por imagen.
- Quiz de estilo.
- Ficha de producto y "más como este".
- UI de tienda en español, responsive.
- Evaluación dense-only vs híbrida.
- Despliegue de demo y README con GIF.

### 6.2 Fuera del alcance del MVP

- Carrito, checkout y pagos.
- Autenticación de usuarios.
- Gestión de inventario real o stock por talla.
- Recomendaciones personalizadas por historial.
- Panel de administración completo.
- Soporte multi-idioma en la interfaz.
- Entrenamiento o fine-tuning de modelos.
- Aplicación móvil nativa.

### 6.3 Extensiones futuras

- Analítica de búsquedas (top queries, zero-results, CTR).
- Embeddings específicos de moda (fashion-specific CLIP).
- Reranking multimodal.
- Búsqueda por múltiples imágenes o por región de la imagen.
- Recomendación por talla y disponibilidad.
- Integración con Shopify o un PIM real.

## 7. Métricas de éxito

### 7.1 Métricas técnicas

| Métrica | Objetivo MVP |
|---|---|
| Precision@10 por atributos (30 queries) | ≥ 0,75 |
| Mejora de híbrida vs dense-only | ≥ +5 puntos porcentuales |
| MRR@10 en queries de modelo exacto | ≥ 0,60 |
| Latencia p95 de búsqueda | ≤ 500 ms en local |
| Latencia p50 | ≤ 150 ms en local |
| Cobertura de catálogo indexado | ≥ 95 % de los productos filtrados |

> Los objetivos son metas de planificación; se ajustarán con la primera medición real.

### 7.2 Métricas de producto (cualitativas en el MVP)

- El usuario encuentra un producto reconocible en menos de 30 segundos.
- El flujo "foto → resultado" se entiende sin explicación.
- El quiz produce resultados coherentes con la ocasión y el color elegidos.
- La tienda se siente como una tienda, no como un dashboard técnico.

## 8. No objetivos

- No es un chatbot. La búsqueda no requiere un LLM generativo.
- No es un sistema de recomendación personalizado.
- No es un motor de precios ni de inventario.
- No busca identificar el modelo exacto al 100 % a partir de una foto: busca acercar al cliente al producto o a una alternativa convincente.

## 9. Supuestos y restricciones

- **Datos:** StockX ofrece metadatos en inglés y un catálogo de marcas reales; se normalizarán color, categoría, material y género. Packet marca su endpoint KDB como deprecated, así que la fuente es una dependencia frágil.
- **Imágenes:** las imágenes de StockX son de alta resolución; se descargarán solo las necesarias y se redimensionarán a 640 px WebP.
- **Hardware:** el desarrollo es CPU-only; CLIP ViT-B-32 es un buen equilibrio entre calidad y velocidad.
- **Precios:** StockX publica precios de mercado, pero la demo usa precios sintéticos etiquetados para evitar ofertas falsas.
- **Licencia:** la fuente no tiene licencia abierta; el catálogo se usa solo en la demo, con atribución y sin redistribución.
- **Tiempo:** 10 días de trabajo efectivo, con margen para imprevistos.

## 10. Guion de demo

### Escenario A — "Vi estos tenis en Instagram"

1. Abrir la home.
2. Arrastrar una captura de unos tenis.
3. Ver la vista previa y pulsar "Buscar".
4. Mostrar resultados con puntuación de similitud.
5. Abrir el primer resultado y señalar marca, modelo, color y material.

### Escenario B — "Quiero botas para una boda"

1. Pulsar "No sé qué busco".
2. Elegir "Fiesta" → "Clásico" → "Negro".
3. Ver los resultados y explicar que el quiz compone una búsqueda con filtros.
4. Quitar el filtro de color y mostrar alternativas.

### Escenario C — "Busco algo minimalista"

1. Escribir "sneakers blancas minimalistas".
2. Mostrar que los resultados entienden el estilo, no solo las palabras exactas.
3. Aplicar filtro de marca y abrir un producto.
4. Mostrar "Más como este".

## 11. Riesgos de producto

| Riesgo | Impacto | Mitigación |
|---|---|---|
| El catálogo no tiene el modelo exacto de la foto | Medio | Mostrar alternativas visualmente cercanas y explicar la similitud. |
| Metadatos incompletos o en otro idioma | Medio | Normalización + filtro de títulos en inglés + fallback visual. |
| El quiz se siente como un formulario | Medio | Tres pasos, lenguaje natural y resultados inmediatos. |
| Precios demo confunden al usuario | Bajo | Etiqueta visible "precio de demostración" en footer y ficha. |
| La búsqueda por foto no es precisa en fotos reales | Medio | Evaluar con imágenes externas y ajustar el umbral de similitud. |

## 12. Enlaces

- [Arquitectura](ARCHITECTURE.md)
- [Datos](DATA.md)
- [Búsqueda](SEARCH.md)
- [API](API.md)
- [Frontend](FRONTEND.md)
- [Roadmap](ROADMAP.md)
