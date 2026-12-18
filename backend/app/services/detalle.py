"""Consultas del detalle de UN producto (vista de detalle).

La clase `Detalle` sigue el patrón de `Catalogo` y `Categoria`:
instancia de `ConectarBD` dedicada a un solo elemento. El atributo
`id` define qué consulta el método; las columnas y la tabla van
escritas directamente en las consultas.

La similitud es de demostración: se deriva del `rank` del producto
(97 - rank % 10) porque la búsqueda visual real aún no existe.
"""

from __future__ import annotations

from psycopg.rows import dict_row

from app.helpers.serializacion import fila_json
from app.services.catalogo import Catalogo
from app.services.conexion import ConectarBD

# Categoría de la BD -> grupo del catálogo (inverso de categorias_home).
GRUPO_POR_CATEGORIA = {
    categoria: grupo
    for grupo, categorias in Catalogo.categorias_home.items()
    for categoria in categorias
}


class Detalle:
    """Ficha de un producto con sus similares, servida desde Postgres.

    Atributos:
        id: id del producto (UUID en texto, como llega del front).
        bd: instancia de ConectarBD que provee la conexión.
    """

    def __init__(self, id_producto: str, bd: ConectarBD | None = None) -> None:
        self.id = id_producto
        self.bd = bd or ConectarBD()

    def ConsultarDetalle(self) -> dict:
        """Trae el producto `self.id` y 8 similares de su grupo.

        Returns:
            dict con:
                producto: fila del producto (+ "similitud" de demo).
                similares: 8 filas del mismo grupo, ordenadas por rank
                    (cada una con "similitud" de demo por posición).
                grupo: clave del grupo (p. ej. "boots").
                total_grupo: pares del grupo (para "Ver los N pares").
                indice: posición del producto dentro del grupo (1-based).
        Raises:
            ValueError: si el producto no existe en la base.
        """
        with self.bd.conexion().cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT *
                FROM products
                WHERE id = %s
                """,
                [self.id],
            )
            fila = cur.fetchone()
        if fila is None:
            raise ValueError(f"Producto no encontrado: {self.id}")

        producto = fila_json(fila)
        grupo = GRUPO_POR_CATEGORIA.get(producto["category"])
        if grupo is None:
            raise ValueError(f"Categoría fuera del catálogo: {producto['category']}")

        categorias = list(Catalogo.categorias_home[grupo])
        producto["similitud"] = 97 - (producto["rank"] % 10)

        with self.bd.conexion().cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT *
                FROM products
                WHERE category = ANY(%s)
                  AND id != %s
                ORDER BY rank
                LIMIT 8
                """,
                [categorias, self.id],
            )
            similares = []
            for posicion, fila_similar in enumerate(cur.fetchall()):
                similar = fila_json(fila_similar)
                similar["similitud"] = 97 - posicion
                similares.append(similar)

        with self.bd.conexion().cursor() as cur:
            cur.execute(
                """
                SELECT count(*)
                FROM products
                WHERE category = ANY(%s)
                """,
                [categorias],
            )
            total_grupo = cur.fetchone()[0]

            cur.execute(
                """
                SELECT count(*)
                FROM products
                WHERE category = ANY(%s)
                  AND rank < %s
                """,
                [categorias, producto["rank"]],
            )
            indice = cur.fetchone()[0] + 1

        return {
            "producto": producto,
            "similares": similares,
            "grupo": grupo,
            "total_grupo": total_grupo,
            "indice": indice,
        }
