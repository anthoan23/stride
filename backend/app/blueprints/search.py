"""Vista de búsqueda: resultados de la búsqueda por texto.

El front envía un POST con body JSON ({"query": "botas chelsea
negras"}); este blueprint genera el vector CLIP de la consulta con
`texto_a_vector`, consulta la colección de Qdrant con `QdrantStore`
y renderiza `buscar.html` con los resultados. Nada viaja por la URL
(igual que en /categoria y /detalle).

`GET /buscar` (sin consulta) muestra el estado vacío: el prompt con
búsquedas de ejemplo. Una consulta vacía o de solo espacios no pasa
a los services: responde 400 (docs/SEARCH.md §10).
"""

from __future__ import annotations

import time

from flask import Blueprint, abort, render_template, request

from app.helpers.etiquetas import ETIQUETAS
from app.services.embeddings import texto_a_vector
from app.services.qdrant_store import QdrantStore

bp = Blueprint("search", __name__)

# Una sola instancia reutiliza la conexión de Qdrant entre peticiones.
_store = QdrantStore()

# Límites de la consulta (docs/SEARCH.md §10): se trunca a 300
# caracteres; la vista muestra 24 resultados fijos, sin paginación.
QUERY_MAX = 300
RESULTADOS = 24

# Búsquedas de ejemplo: el estado vacío las ofrece como atajos.
SUGERENCIAS = [
    "botas chelsea negras",
    "sneakers blancas minimalistas",
    "mocasines de cuero",
    "sandalias beige",
    "botas para la nieve",
]


@bp.get("/buscar")
def buscar_vacio():
    """Vista directa sin consulta: prompt y sugerencias."""
    return render_template(
        "buscar.html",
        query=None,
        productos=[],
        total=0,
        took_ms=0,
        sugerencias=SUGERENCIAS,
        etiquetas=ETIQUETAS,
    )


@bp.post("/buscar")
def buscar():
    """Recibe la consulta en el body JSON y renderiza los resultados."""
    datos = request.get_json(silent=True) or {}
    query = str(datos.get("query") or "").strip()

    if not query:
        abort(400)
    if len(query) > QUERY_MAX:
        query = query[:QUERY_MAX]

    inicio = time.perf_counter()
    try:
        vector = texto_a_vector(query)
        productos = _store.buscar_texto(query, vector, limit=RESULTADOS)
    except Exception:
        # Qdrant caído o modelo indisponible: la vista no puede
        # responder con datos, así que es un 503, no un 500.
        abort(503)
    took_ms = int((time.perf_counter() - inicio) * 1000)

    return render_template(
        "buscar.html",
        query=query,
        productos=productos,
        total=len(productos),
        took_ms=took_ms,
        sugerencias=SUGERENCIAS,
        etiquetas=ETIQUETAS,
    )
