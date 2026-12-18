"""Módulo Categoría: vista de catálogo por categoría.

El front envía un POST con body JSON ({"categoria": "...", "page": N});
este blueprint recibe el nombre, consulta los productos de ESA categoría
con la clase `Categoria` y renderiza `categoria.html` con el nombre de
la categoría. Nada viaja por la URL.
"""

from __future__ import annotations

from flask import Blueprint, abort, render_template, request

from app.helpers.etiquetas import ETIQUETAS, ETIQUETAS_GRUPOS
from app.services.catalogo import Catalogo
from app.services.categoria import Categoria

bp = Blueprint("categoria", __name__)

# Los totales por grupo (para los chips) vienen de Catalogo.total();
# los productos de la vista los consulta la clase Categoria.
_catalogo = Catalogo()

PAGE_SIZE_CATEGORIA = 12


@bp.post("/categoria")
def categoria():
    """Recibe la categoría en el body JSON y renderiza su catálogo."""
    datos = request.get_json(silent=True) or {}
    categoria = str(datos.get("categoria") or "").strip()

    try:
        page = int(datos.get("page") or 1)
    except (TypeError, ValueError):
        abort(400)

    if categoria not in Catalogo.categorias_home:
        abort(400)

    consulta = Categoria(categoria).ConsultarCategoria(page=page, page_size=PAGE_SIZE_CATEGORIA)

    grupos = [(key, ETIQUETAS_GRUPOS[key]) for key in Catalogo.categorias_home]

    return render_template(
        "categoria.html",
        categoria=categoria,
        categoria_label=ETIQUETAS_GRUPOS[categoria],
        totales=_catalogo.total(),
        total_grupo=consulta["total_grupo"],
        productos=consulta["productos"],
        page=consulta["page"],
        pages=consulta["pages"],
        grupos=grupos,
        etiquetas=ETIQUETAS,
    )
