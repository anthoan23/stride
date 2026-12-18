"""Consultas de UNA categoría del catálogo (vista de categoría).

La clase `Categoria` sigue el patrón de `Catalogo`: instancia de
`ConectarBD`, pero dedicada a un solo grupo. El atributo `categoria`
define qué consulta el método; las columnas y la tabla son siempre las
mismas, así que van escritas directamente en las consultas.
"""

from __future__ import annotations

from psycopg.rows import dict_row

from app.helpers.serializacion import fila_json
from app.services.catalogo import Catalogo
from app.services.conexion import ConectarBD


class Categoria:
    """Catálogo de una sola categoría, servido desde Postgres.

    Atributos:
        categoria: nombre del grupo (clave de Catalogo.categorias_home,
            p. ej. "sandalias"); define qué consulta el método.
        bd: instancia de ConectarBD que provee la conexión.
    """

    def __init__(self, categoria: str, bd: ConectarBD | None = None) -> None:
        self.categoria = categoria
        self.bd = bd or ConectarBD()

    def ConsultarCategoria(self, page: int = 1, page_size: int = 12) -> dict:
        """Trae los productos de `self.categoria`, paginados.

        Args:
            page: página solicitada (1-based).
            page_size: productos por página (12 en la vista de categoría).

        Returns:
            dict con:
                productos: filas de esta página (dicts).
                total_grupo: total de pares de esta categoría.
                page / page_size / pages: paginación.
        """
        if self.categoria not in Catalogo.categorias_home:
            raise ValueError(f"Categoría desconocida: {self.categoria}")

        page = max(1, int(page))
        page_size = max(1, int(page_size))
        offset = (page - 1) * page_size
        categorias = list(Catalogo.categorias_home[self.categoria])

        with self.bd.conexion().cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT *
                FROM products
                WHERE category = ANY(%s)
                ORDER BY rank
                LIMIT %s OFFSET %s
                """,
                [categorias, page_size, offset],
            )
            productos = [fila_json(fila) for fila in cur.fetchall()]

        with self.bd.conexion().cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM products WHERE category = ANY(%s)",
                [categorias],
            )
            total_grupo = cur.fetchone()[0]

        return {
            "productos": productos,
            "total_grupo": total_grupo,
            "page": page,
            "page_size": page_size,
            "pages": max(1, -(-total_grupo // page_size)),
        }
