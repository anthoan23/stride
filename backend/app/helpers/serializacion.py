"""Serialización de filas de la base de datos.

psycopg devuelve los valores con sus tipos nativos de Postgres
(id como UUID, price_demo como Decimal); JSON y las plantillas no
los entienden, así que las consultas entregan sus filas convertidas
con `fila_json`.
"""

from __future__ import annotations

from decimal import Decimal
from uuid import UUID


def fila_json(fila: dict) -> dict:
    """Convierte los tipos de BD (UUID, Decimal) a tipos de JSON.

    Args:
        fila: fila de la consulta, como dict (cursor con dict_row).

    Returns:
        Copia de la fila con `id` como str y `price_demo` como float.
    """
    item = dict(fila)
    if isinstance(item.get("id"), UUID):
        item["id"] = str(item["id"])
    if isinstance(item.get("price_demo"), Decimal):
        item["price_demo"] = float(item["price_demo"])
    return item
