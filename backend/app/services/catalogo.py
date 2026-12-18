"""Consultas del catálogo para alimentar la vista principal.

La clase `Catalogo` usa `ConectarBD` y trae SOLO la página necesaria
para mostrar el catálogo: 4 productos por cada uno de los 5 grupos
(20 por página), nunca los 12.000 modelos completos.

Las columnas y la tabla son siempre las mismas, así que van escritas
directamente en las consultas.
"""

from __future__ import annotations

from psycopg.rows import dict_row

from app.helpers.serializacion import fila_json
from app.services.conexion import ConectarBD


class Catalogo:
    """Catálogo de productos servido desde Postgres.

    Atributos:
        bd: instancia de ConectarBD que provee la conexión.
        categorias_home: los 5 grupos del catálogo (grupo -> categorías
            de la BD que lo forman). Los 5 grupos suman los 12.000
            productos: nada queda fuera.
        por_pagina_categoria: cuántos productos de cada grupo trae
            cada página (4 × 5 grupos = 20 por página).
    """

    # Grupo del catálogo -> categorías de la BD que lo forman.
    categorias_home = {
        "sneakers": ("sneakers",),
        "boots": ("boots",),
        "sandalias": ("sandals", "slippers"),
        "formal": ("formal", "loafers"),
        "casuales": ("clogs", "flats", "heels"),
    }
    por_pagina_categoria = 4

    def __init__(self, bd: ConectarBD | None = None) -> None:
        self.bd = bd or ConectarBD()

    def total(self) -> dict[str, int]:
        """Total de productos por grupo del catálogo (sin filtrar).

        Returns:
            dict con el conteo de cada grupo. El total general se
            calcula en el frontend sumando estos valores.
        """
        todas = [
            categoria
            for categorias in self.categorias_home.values()
            for categoria in categorias
        ]
        with self.bd.conexion().cursor() as cur:
            cur.execute(
                """
                SELECT category, count(*)
                FROM products
                WHERE category = ANY(%s)
                GROUP BY category
                """,
                [todas],
            )
            conteos = {fila[0]: fila[1] for fila in cur.fetchall()}

        return {
            grupo: sum(conteos.get(categoria, 0) for categoria in categorias)
            for grupo, categorias in self.categorias_home.items()
        }

    def consultar(self, page: int = 1) -> dict:
        """Trae una página del catálogo: 4 productos por grupo.

        La página N devuelve los productos en la posición
        (N-1)*4 + 1 .. N*4 de cada grupo (ordenados por rank),
        combinados: 4 × 5 grupos = 20 productos por página.

        Args:
            page: página solicitada (1-based).

        Returns:
            dict con:
                productos: lista de filas (dicts) de esta página.
                totales: conteo por grupo (el front los suma).
                page / page_size / pages: paginación.
        """
        page = max(1, int(page))
        offset = (page - 1) * self.por_pagina_categoria

        params: list = []
        subconsultas = []
        for categorias in self.categorias_home.values():
            subconsultas.append(f"""
                (SELECT id, name, brand, category, color, material, gender,
                        price_demo, description, image_url, release_year
                 FROM products
                 WHERE category = ANY(%s)
                 ORDER BY rank
                 LIMIT {self.por_pagina_categoria} OFFSET %s)
            """)
            params.append(list(categorias))
            params.append(offset)

        sql = " UNION ALL ".join(subconsultas)

        with self.bd.conexion().cursor(row_factory=dict_row) as cur:
            cur.execute(sql, params)
            productos = [fila_json(fila) for fila in cur.fetchall()]

        totales = self.total()
        pages = max(
            (t + self.por_pagina_categoria - 1) // self.por_pagina_categoria
            for t in totales.values()
        ) if totales else 1

        return {
            "productos": productos,
            "totales": totales,
            "page": page,
            "page_size": self.por_pagina_categoria * len(self.categorias_home),
            "pages": max(1, pages),
        }
