"""Módulo Categoría: vista de catálogo por categoría.

El front envía un POST con body JSON ({"categoria": "...", "page": N});
este blueprint recibe el nombre, consulta los productos de ESA categoría
con la clase `Categoria` y renderiza `categoria.html` con el nombre de
la categoría. Nada viaja por la URL.
"""

from __future__ import annotations

from decimal import Decimal
from uuid import UUID

from flask import Blueprint, abort, render_template, request

from app.services.catalogo import Catalogo
from app.services.categoria import Categoria

bp = Blueprint("categoria", __name__)

# Los totales por grupo (para los chips) vienen de Catalogo.total();
# los productos de la vista los consulta la clase Categoria.
_catalogo = Catalogo()

PAGE_SIZE_CATEGORIA = 12

ETIQUETAS_GRUPOS: dict[str, str] = {
    "sneakers": "Sneakers",
    "boots": "Botas",
    "sandalias": "Sandalias",
    "formal": "Formal",
    "casuales": "Casuales",
}

ETIQUETAS: dict[str, dict[str, str]] = {
    "colores": {
        "black": "Negro", "white": "Blanco", "brown": "Marrón", "beige": "Beige",
        "grey": "Gris", "red": "Rojo", "pink": "Rosa", "green": "Verde",
        "blue": "Azul", "silver": "Plata", "yellow": "Amarillo", "purple": "Morado",
        "orange": "Naranja", "other": "Multicolor",
    },
    "materiales": {
        "leather": "Cuero", "suede": "Gamuza", "mesh": "Malla", "synthetic": "Sintético",
        "canvas": "Lona", "knit": "Punto", "textile": "Textil", "rubber": "Goma",
        "unknown": "No especificado",
    },
}


def _serializar(productos: list[dict]) -> list[dict]:
    """UUID y Decimal no son serializables en Jinja/JSON: se convierten."""
    serializados = []
    for producto in productos:
        item = dict(producto)
        if isinstance(item.get("id"), UUID):
            item["id"] = str(item["id"])
        if isinstance(item.get("price_demo"), Decimal):
            item["price_demo"] = float(item["price_demo"])
        serializados.append(item)
    return serializados


@bp.app_template_filter("miles")
def miles(valor: int) -> str:
    """Formatea números con separador de miles: 10162 -> 10.162."""
    return f"{valor:,.0f}".replace(",", ".")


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
        productos=_serializar(consulta["productos"]),
        page=consulta["page"],
        pages=consulta["pages"],
        grupos=grupos,
        etiquetas=ETIQUETAS,
    )
