"""Generación de vectores CLIP para las consultas del buscador.

El modelo (`sentence-transformers/clip-ViT-B-32`) se carga UNA vez y
se reutiliza en todas las peticiones: ocupa ~350 MB de RAM, así que
no puede recargarse por request. Es el mismo modelo que usa
`scripts/build_index.py` para las imágenes del catálogo, por eso una
consulta de texto vive en el mismo espacio vectorial que las fotos.

El singleton es perezoso (carga en la primera búsqueda) y está
protegido con un candado: gunicorn corre con varios hilos y dos
peticiones simultáneas no deben cargar el modelo dos veces.
"""

from __future__ import annotations

import os
import threading

# Nombre del modelo configurable; si la variable falta o queda el
# marcador de .env, se usa el modelo documentado (docs/SEARCH.md §2).
MODELO = os.getenv("CLIP_MODEL") or "sentence-transformers/clip-ViT-B-32"

_candado = threading.Lock()
_modelo = None


def _cargar_modelo():
    """Devuelve el modelo compartido, cargándolo solo la primera vez."""
    global _modelo
    if _modelo is None:
        with _candado:
            if _modelo is None:  # doble check: otra hebra pudo cargarlo
                from sentence_transformers import SentenceTransformer

                _modelo = SentenceTransformer(MODELO)
    return _modelo


def texto_a_vector(texto: str) -> list[float]:
    """Convierte una consulta de texto en su vector CLIP (512 dims).

    El vector sale L2-normalizado (norma 1) para usar distancia
    coseno en Qdrant, igual que los embeddings del catálogo.

    Args:
        texto: consulta del usuario (ya validada por el blueprint).

    Returns:
        Lista de 512 floats con norma 1.
    """
    modelo = _cargar_modelo()
    vector = modelo.encode(
        texto,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False,
    )
    return vector.tolist()
