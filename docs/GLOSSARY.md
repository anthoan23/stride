# Glosario

Términos que aparecen en la documentación y en las conversaciones técnicas del proyecto.

## A

**ANN (Approximate Nearest Neighbors)**
Búsqueda aproximada de vecinos más cercanos. En lugar de comparar contra todos los vectores, usa una estructura como HNSW para encontrar candidatos muy rápido, con una pequeña pérdida de exactitud.

**Atributo / payload**
Datos asociados a un vector en Qdrant (marca, color, categoría, precio). Permiten filtrar y mostrar información sin consultar otra base de datos.

## B

**BM25**
Algoritmo de ranking léxico basado en frecuencia de términos. Encuentra coincidencias exactas de palabras y nombres de modelo; complementa la búsqueda semántica.

**Batch**
Lote de elementos procesados juntos. En la ingesta, las imágenes se embeben en batches para aprovechar mejor la CPU.

## C

**CLIP (Contrastive Language–Image Pre-training)**
Modelo que proyecta imágenes y texto al mismo espacio vectorial. Permite comparar una foto con la descripción "botas negras" y medir su similitud.

**Colección**
Equivalente a una tabla en Qdrant. Stride usa la colección `products`.

**Coseno (similitud)**
Medida del ángulo entre dos vectores. Va de -1 a 1; en embeddings normalizados, valores más altos indican mayor similitud.

**Cuantización**
Reducción de la precisión de los vectores (por ejemplo, de float32 a int8) para ahorrar memoria y acelerar la búsqueda. Se compensa con un rescore de los candidatos.

## D

**Denso (vector)**
Vector de dimensión fija que representa el significado de un texto o una imagen. CLIP produce vectores densos de 512 dimensiones.

**Disperso (vector)**
Vector con pocas dimensiones no nulas, típico de representaciones léxicas como BM25. Qdrant lo almacena de forma eficiente.

## E

**Embedding**
Representación numérica de un texto, imagen o producto en un espacio vectorial. La distancia entre embeddings refleja similitud semántica o visual.

**Evaluación offline**
Medición de la calidad de búsqueda con un set de consultas y juicios de relevancia, sin usuarios reales.

## F

**Faceta**
Conteo de valores de un atributo (por ejemplo, cuántos productos hay por color) para construir filtros.

**Filtro**
Restricción sobre el payload (categoría = boots, color = black). En Qdrant se aplica junto con la búsqueda vectorial.

## H

**HNSW (Hierarchical Navigable Small World)**
Estructura de índice aproximado que permite buscar vecinos cercanos en milisegundos. Qdrant la usa por defecto.

**Híbrida (búsqueda)**
Combinación de búsqueda densa (semántica) y dispersa (léxica). Stride la usa para consultas de texto.

## I

**Idempotencia**
Propiedad de una operación que se puede repetir sin cambiar el resultado. La ingesta usa IDs deterministas para no duplicar productos.

## M

**MRR (Mean Reciprocal Rank)**
Métrica de ranking: promedio de 1 / posición del primer resultado correcto. Útil cuando hay una respuesta claramente relevante.

## P

**Payload**
Ver "Atributo".

**Precision@k**
Proporción de los primeros `k` resultados que son relevantes. En Stride se mide por atributos esperados.

**Prefetch**
Consulta previa en Qdrant que genera candidatos para una fusión posterior. La búsqueda híbrida usa un prefetch denso y otro disperso.

## Q

**Qdrant**
Base de datos vectorial open source escrita en Rust. Soporta vectores densos y dispersos, filtros, cuantización y búsqueda híbrida.

## R

**Recall@k**
Proporción de elementos relevantes que aparecen en los primeros `k` resultados. Útil cuando hay muchos resultados válidos.

**Rescore**
Segunda puntuación de los candidatos usando los vectores originales de mayor precisión, después de una búsqueda cuantizada.

**RRF (Reciprocal Rank Fusion)**
Método para fusionar rankings de varias consultas: cada resultado suma `1 / (k + posición)`. No requiere que los scores sean comparables.

## S

**Score**
Puntuación de un resultado. En búsqueda densa es similitud coseno; en híbrida es un valor RRF sin escala probabilística.

**Set de evaluación**
Conjunto de consultas y resultados esperados usado para medir la calidad de búsqueda.

**Sparse vector**
Ver "Disperso".

## T

**Top-k**
Los `k` mejores resultados de una búsqueda.

## V

**Vector DB**
Base de datos especializada en almacenar y buscar vectores de alta dimensión.

**ViT-B-32**
Variante de CLIP con Vision Transformer Base y parches de 32 × 32. Es rápida en CPU y adecuada para un demo.

## Z

**Zero-shot**
Uso de un modelo preentrenado sin entrenarlo para la tarea específica. CLIP es zero-shot para búsqueda texto-imagen.

## Enlaces

- [Búsqueda](SEARCH.md)
- [Datos](DATA.md)
- [Arquitectura](ARCHITECTURE.md)
