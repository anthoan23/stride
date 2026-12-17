"""Endpoint del catálogo: JSON con 20 modelos al azar y el total disponible.

La vista consume este endpoint para alimentar el catálogo sin traer los
12.000 modelos de la base de datos. También sirve las imágenes del
catálogo desde `data/images/` (locales, nunca versionadas ni subidas).
"""

from __future__ import annotations

import os
from decimal import Decimal
from pathlib import Path
from uuid import UUID

from flask import Blueprint, abort, jsonify, request, send_from_directory

from app.services.catalogo import Catalogo

bp = Blueprint("catalogo", __name__)

# Una sola instancia reutiliza la conexión entre peticiones.
_catalogo = Catalogo()

# Carpeta local de imágenes: configurable con MEDIA_DIR (en Docker, el
# compose monta ./data/images en /app/media y define MEDIA_DIR=/app/media).
MEDIA_DIR = Path(os.getenv("MEDIA_DIR", Path(__file__).resolve().parents[3] / "data" / "images"))


@bp.get("/api/catalogo")
def catalogo():
    """Devuelve 20 modelos (4 por categoría) y los totales por categoría.

    El total general lo suma el frontend a partir de `totales`.
    """
    page = request.args.get("page", default=1, type=int)
    data = _catalogo.consultar(page=page)

    # UUID y Decimal no son serializables a JSON: se convierten aquí.
    serializados = []
    for producto in data["productos"]:
        item = dict(producto)
        if isinstance(item.get("id"), UUID):
            item["id"] = str(item["id"])
        if isinstance(item.get("price_demo"), Decimal):
            item["price_demo"] = float(item["price_demo"])
        serializados.append(item)

    return jsonify({
        "totales": data["totales"],
        "page": data["page"],
        "pages": data["pages"],
        "page_size": data["page_size"],
        "productos": serializados,
    })


@bp.get("/media/products/<path:filename>")
def media(filename: str):
    """Sirve una imagen del catálogo desde el disco local."""
    if not filename.endswith(".webp"):
        abort(404)
    return send_from_directory(MEDIA_DIR, filename)
