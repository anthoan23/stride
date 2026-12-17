"""Consultas del catálogo para alimentar la vista principal.

La clase `Catalogo` usa `ConectarBD` y trae SOLO la página necesaria
para mostrar el catálogo: 4 productos por cada una de las 5 categorías
principales (20 por página), nunca los 12.000 modelos completos.

Las columnas de la tabla están declaradas como atributos de la clase:
los métodos consultan usando sus propios atributos.
"""

from __future__ import annotations

from psycopg.rows import dict_row

from app.services.conexion import ConectarBD


class Catalogo:
    """Catálogo de productos servido desde Postgres.

    Atributos de tabla (columnas de la tabla `products`, usados por todos
    los métodos de la clase):

        tabla, id, nombre, marca, categoria, color, material, genero,
        precio, descripcion, imagen, anio, rank

    Atributos de conexión:
        bd: instancia de ConectarBD que provee la conexión.
        categorias_home: las 5 categorías del catálogo.
        por_pagina_categoria: cuántos productos de cada categoría trae
            cada página (4 × 5 categorías = 20 por página).
    """

    # ----------------------------- tabla y columnas ---------------------
    tabla = "products"
    id = "id"
    nombre = "name"
    marca = "brand"
    categoria = "category"
    color = "color"
    material = "material"
    genero = "gender"
    precio = "price_demo"
    descripcion = "description"
    imagen = "image_url"
    anio = "release_year"
    rank = "rank"

    # ----------------------------- catálogo paginado ---------------------
    # Grupo del catálogo -> categorías de la BD que lo forman.
    # Los 5 grupos suman los 12.000 productos: nada queda fuera.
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
            dict con el conteo de cada grupo, p. ej.
            {"sneakers": 10162, "boots": 650, ...}. El total general se
            calcula en el frontend sumando estos valores.
        """
        todas = [
            categoria
            for categorias in self.categorias_home.values()
            for categoria in categorias
        ]
        placeholders = ", ".join("%s" for _ in todas)
        sql = f"""
            SELECT {self.categoria}, count(*)
            FROM {self.tabla}
            WHERE {self.categoria} IN ({placeholders})
            GROUP BY {self.categoria}
        """
        with self.bd.conexion().cursor() as cur:
            cur.execute(sql, todas)
            conteos = {fila[0]: fila[1] for fila in cur.fetchall()}

        return {
            grupo: sum(conteos.get(categoria, 0) for categoria in categorias)
            for grupo, categorias in self.categorias_home.items()
        }

    def consultar(self, page: int = 1) -> dict:
        """Trae una página del catálogo: 4 productos por categoría.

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

        columnas = ", ".join([
            self.id,
            self.nombre,
            self.marca,
            self.categoria,
            self.color,
            self.material,
            self.genero,
            self.precio,
            self.descripcion,
            self.imagen,
            self.anio,
        ])

        params: list = []
        subconsultas = []
        for categorias in self.categorias_home.values():
            subconsultas.append(f"""
                (SELECT {columnas}
                 FROM {self.tabla}
                 WHERE {self.categoria} = ANY(%s)
                 ORDER BY {self.rank}
                 LIMIT {self.por_pagina_categoria} OFFSET %s)
            """)
            params.append(list(categorias))
            params.append(offset)

        sql = " UNION ALL ".join(subconsultas)

        with self.bd.conexion().cursor(row_factory=dict_row) as cur:
            cur.execute(sql, params)
            productos = cur.fetchall()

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
