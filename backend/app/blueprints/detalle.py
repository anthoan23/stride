"""Módulo Detalle: ficha de un producto.

El front envía un POST con body JSON ({"id": "..."}); este blueprint
consulta el producto con la clase `Detalle` y renderiza `detalle.html`
con la ficha y sus similares. Nada viaja por la URL (igual que en
/categoria).
"""

from __future__ import annotations

from uuid import UUID

from flask import Blueprint, abort, render_template, request

from app.helpers.etiquetas import COLORES_HEX, ETIQUETAS, ETIQUETAS_GRUPOS
from app.services.detalle import Detalle

bp = Blueprint("detalle", __name__)


@bp.post("/detalle")
def detalle():
    """Recibe el id en el body JSON y renderiza la ficha del producto."""
    datos = request.get_json(silent=True) or {}
    id_producto = str(datos.get("id") or "").strip()

    try:
        UUID(id_producto)
    except ValueError:
        abort(404)

    try:
        consulta = Detalle(id_producto).ConsultarDetalle()
    except ValueError:
        abort(404)

    return render_template(
        "detalle.html",
        producto=consulta["producto"],
        similares=consulta["similares"],
        categoria=consulta["grupo"],
        categoria_label=ETIQUETAS_GRUPOS[consulta["grupo"]],
        total_grupo=consulta["total_grupo"],
        indice=consulta["indice"],
        etiquetas=ETIQUETAS,
        colores_hex=COLORES_HEX,
    )
