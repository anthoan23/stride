#!/usr/bin/env python3
"""Construye la colección vectorial de Stride en Qdrant.

Uso (desde ``backend/``)::

    # Primera vez o reconstrucción completa
    uv run python scripts/build_index.py --recreate

    # Reutiliza la colección y el cache de embeddings existentes
    uv run python scripts/build_index.py

Flujo:
1. Lee y valida el catálogo local.
2. Calcula (o reutiliza) los embeddings CLIP.
3. Crea la colección ``products`` en Qdrant.
4. Sube los productos con vector denso y BM25.
5. Verifica el número de puntos indexados.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
from pathlib import Path
from typing import Any

import numpy as np
import pyarrow.parquet as pq
from dotenv import load_dotenv
from PIL import Image
from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer

# ---------------------------------------------------------------------------
# Configuración
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
EMBEDDINGS_DIR = DATA_DIR / "embeddings"
EMBEDDINGS_PATH = EMBEDDINGS_DIR / "clip.npy"
EMBEDDINGS_META_PATH = EMBEDDINGS_DIR / "clip.meta.json"

EMBEDDING_DIM = 512
EMBEDDING_BATCH_SIZE = 64
UPSERT_BATCH_SIZE = 256

# Carga .env antes de leer la configuración del proyecto.
for env_file in (PROJECT_ROOT / ".env", PROJECT_ROOT / "backend" / ".env"):
    if env_file.is_file():
        load_dotenv(env_file, override=False)

QDRANT_URL = os.getenv("QDRANT_URL") or "http://localhost:6333"
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY") or None
COLLECTION = os.getenv("QDRANT_COLLECTION") or "products"
MODEL_NAME = os.getenv("CLIP_MODEL") or "sentence-transformers/clip-ViT-B-32"

# Columnas que se leen del parquet y campos que se guardan en Qdrant.
PAYLOAD_FIELDS = (
    "id",
    "source_id",
    "sku",
    "title",
    "brand",
    "model",
    "category",
    "subcategory",
    "product_type",
    "color",
    "colors_all",
    "colorway",
    "material",
    "gender",
    "release_year",
    "price_demo",
    "currency",
    "image_path",
    "image_width",
    "image_height",
    "product_url",
)
PARQUET_COLUMNS = (*PAYLOAD_FIELDS, "search_text")

# Índices de payload usados por los filtros y las facetas.
PAYLOAD_INDEXES = (
    ("brand", models.PayloadSchemaType.KEYWORD),
    ("category", models.PayloadSchemaType.KEYWORD),
    ("subcategory", models.PayloadSchemaType.KEYWORD),
    ("product_type", models.PayloadSchemaType.KEYWORD),
    ("color", models.PayloadSchemaType.KEYWORD),
    ("colors_all", models.PayloadSchemaType.KEYWORD),
    ("material", models.PayloadSchemaType.KEYWORD),
    ("gender", models.PayloadSchemaType.KEYWORD),
    ("release_year", models.PayloadSchemaType.INTEGER),
    ("price_demo", models.PayloadSchemaType.FLOAT),
)

logger = logging.getLogger("stride.build_index")


# ---------------------------------------------------------------------------
# Catálogo
# ---------------------------------------------------------------------------
def image_path(row: dict[str, Any]) -> Path:
    """Devuelve la ruta absoluta de la imagen de un producto."""
    raw = row.get("image_path")
    if not raw:
        raise SystemExit(f"El producto {row['id']} no tiene image_path.")
    path = Path(str(raw)).expanduser()
    return path if path.is_absolute() else DATA_DIR / path


def search_text(row: dict[str, Any]) -> str:
    """Normaliza el texto que se indexa como BM25."""
    text = " ".join(str(row.get("search_text") or "").split())
    if not text:
        raise SystemExit(f"El producto {row['id']} no tiene search_text.")
    return text


def build_payload(row: dict[str, Any]) -> dict[str, Any]:
    """Selecciona los metadatos que viajan en el payload de Qdrant."""
    return {field: row.get(field) for field in PAYLOAD_FIELDS}


def load_products() -> list[dict[str, Any]]:
    """Lee el parquet y valida columnas, IDs e imágenes."""
    parquet_path = DATA_DIR / "products.parquet"
    if not parquet_path.is_file():
        raise SystemExit(f"No existe el catálogo: {parquet_path}")

    schema = pq.read_schema(parquet_path)
    missing_columns = set(PARQUET_COLUMNS) - set(schema.names)
    if missing_columns:
        raise SystemExit(
            "Faltan columnas en el catálogo: " + ", ".join(sorted(missing_columns))
        )

    rows = pq.read_table(parquet_path, columns=list(PARQUET_COLUMNS)).to_pylist()
    if not rows:
        raise SystemExit("El catálogo no tiene productos.")

    ids = [str(row["id"]) for row in rows]
    if len(ids) != len(set(ids)):
        raise SystemExit("El catálogo contiene IDs duplicados.")

    missing_images = []
    for row in rows:
        path = image_path(row)
        if not path.is_file():
            missing_images.append(str(path))
    if missing_images:
        sample = "\n".join(f"  - {path}" for path in missing_images[:10])
        raise SystemExit(f"Faltan {len(missing_images)} imágenes:\n{sample}")

    logger.info("Catálogo válido: %d productos", len(rows))
    return rows


# ---------------------------------------------------------------------------
# Embeddings
# ---------------------------------------------------------------------------
def load_cached_embeddings(rows: list[dict[str, Any]]) -> np.ndarray | None:
    """Reutiliza el cache si pertenece al mismo modelo y catálogo."""
    if not (EMBEDDINGS_PATH.is_file() and EMBEDDINGS_META_PATH.is_file()):
        return None

    try:
        meta = json.loads(EMBEDDINGS_META_PATH.read_text(encoding="utf-8"))
        embeddings = np.load(EMBEDDINGS_PATH)
    except (OSError, ValueError, json.JSONDecodeError):
        return None

    expected_ids = [str(row["id"]) for row in rows]
    if (
        meta.get("model") == MODEL_NAME
        and meta.get("ids") == expected_ids
        and embeddings.shape == (len(rows), EMBEDDING_DIM)
    ):
        logger.info("Reutilizando embeddings de %s", EMBEDDINGS_PATH)
        return embeddings

    logger.warning("Cache de embeddings inválido; se recalcula.")
    return None


def build_embeddings(rows: list[dict[str, Any]]) -> np.ndarray:
    """Calcula embeddings CLIP normalizados y los guarda en disco."""
    cached = load_cached_embeddings(rows)
    if cached is not None:
        return cached

    logger.info("Cargando modelo CLIP: %s", MODEL_NAME)
    model = SentenceTransformer(MODEL_NAME)
    embeddings = np.empty((len(rows), EMBEDDING_DIM), dtype=np.float32)

    for start in range(0, len(rows), EMBEDDING_BATCH_SIZE):
        batch = rows[start : start + EMBEDDING_BATCH_SIZE]
        images = []
        try:
            for row in batch:
                with Image.open(image_path(row)) as image:
                    images.append(image.convert("RGB"))

            batch_vectors = model.encode(
                images,
                batch_size=EMBEDDING_BATCH_SIZE,
                normalize_embeddings=True,
                convert_to_numpy=True,
                show_progress_bar=False,
            )
        finally:
            for image in images:
                image.close()

        batch_vectors = np.asarray(batch_vectors, dtype=np.float32)
        expected_shape = (len(batch), EMBEDDING_DIM)
        if batch_vectors.shape != expected_shape:
            raise SystemExit(
                f"Embeddings con forma {batch_vectors.shape}; "
                f"se esperaba {expected_shape}."
            )

        embeddings[start : start + len(batch)] = batch_vectors
        logger.info("Embeddings %d/%d", start + len(batch), len(rows))

    EMBEDDINGS_DIR.mkdir(parents=True, exist_ok=True)
    np.save(EMBEDDINGS_PATH, embeddings)
    EMBEDDINGS_META_PATH.write_text(
        json.dumps(
            {
                "model": MODEL_NAME,
                "ids": [str(row["id"]) for row in rows],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    logger.info("Embeddings guardados en %s", EMBEDDINGS_PATH)
    return embeddings


# ---------------------------------------------------------------------------
# Qdrant
# ---------------------------------------------------------------------------
def connect_qdrant() -> QdrantClient:
    """Crea el cliente y comprueba la conexión con Qdrant."""
    try:
        client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
        client.get_collections()
    except Exception as exc:
        raise SystemExit(
            f"No se pudo conectar con Qdrant en {QDRANT_URL}: {exc}"
        ) from exc
    return client


def create_collection(client: QdrantClient, recreate: bool) -> None:
    """Crea la colección con vectores denso/BM25 y los índices de payload."""
    if client.collection_exists(COLLECTION):
        if not recreate:
            logger.info("Usando colección existente %s", COLLECTION)
            return
        logger.info("Eliminando colección %s", COLLECTION)
        client.delete_collection(COLLECTION)

    client.create_collection(
        collection_name=COLLECTION,
        vectors_config={
            "clip": models.VectorParams(
                size=EMBEDDING_DIM,
                distance=models.Distance.COSINE,
            ),
        },
        sparse_vectors_config={
            "bm25": models.SparseVectorParams(modifier=models.Modifier.IDF),
        },
        quantization_config=models.ScalarQuantization(
            scalar=models.ScalarQuantizationConfig(
                type=models.ScalarType.INT8,
                always_ram=True,
            )
        ),
    )

    for field_name, field_schema in PAYLOAD_INDEXES:
        client.create_payload_index(
            collection_name=COLLECTION,
            field_name=field_name,
            field_schema=field_schema,
        )

    logger.info("Colección %s creada", COLLECTION)


def upsert_products(
    client: QdrantClient,
    rows: list[dict[str, Any]],
    embeddings: np.ndarray,
) -> None:
    """Sube los productos en lotes con vector denso y BM25."""
    for start in range(0, len(rows), UPSERT_BATCH_SIZE):
        batch = rows[start : start + UPSERT_BATCH_SIZE]
        points = [
            models.PointStruct(
                id=str(row["id"]),
                vector={
                    "clip": embeddings[start + index].tolist(),
                    "bm25": models.Document(
                        text=search_text(row),
                        model="Qdrant/bm25",
                    ),
                },
                payload=build_payload(row),
            )
            for index, row in enumerate(batch)
        ]
        client.upsert(collection_name=COLLECTION, points=points, wait=True)
        logger.info("Upsert %d/%d", start + len(batch), len(rows))


def verify_index(client: QdrantClient, expected: int) -> None:
    """Comprueba el conteo final y muestra un producto de ejemplo."""
    count = client.count(collection_name=COLLECTION, exact=True).count
    logger.info("Puntos indexados: %d", count)
    if count != expected:
        raise SystemExit(f"Se esperaban {expected} puntos y hay {count}.")

    points, _ = client.scroll(
        collection_name=COLLECTION,
        limit=1,
        with_payload=True,
    )
    if points:
        payload = points[0].payload or {}
        logger.info("Ejemplo: %s | %s", payload.get("brand"), payload.get("title"))


# ---------------------------------------------------------------------------
# Punto de entrada
# ---------------------------------------------------------------------------
def main() -> int:
    """Ejecuta el pipeline de ingesta completo."""
    parser = argparse.ArgumentParser(
        description="Construye la colección vectorial de Stride en Qdrant."
    )
    parser.add_argument(
        "--recreate",
        action="store_true",
        help="Elimina la colección existente antes de indexar.",
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        datefmt="%H:%M:%S",
    )

    rows = load_products()
    embeddings = build_embeddings(rows)
    client = connect_qdrant()
    create_collection(client, recreate=args.recreate)
    upsert_products(client, rows, embeddings)
    verify_index(client, expected=len(rows))

    logger.info("Índice listo.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
