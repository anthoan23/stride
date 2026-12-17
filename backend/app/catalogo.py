"""Consultas del catálogo para alimentar la vista principal.

La clase `Catalogo` usa `ConectarBD` y trae solo los ~20 zapatos
necesarios para mostrar el catálogo (al azar), nunca los 12.000
modelos completos.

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
        limite: cuántos zapatos trae `consultar` por defecto.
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

    limite = 20

    def __init__(self, bd: ConectarBD | None = None) -> None:
        self.bd = bd or ConectarBD()

    def total(self) -> int:
        """Total de registros del catálogo (sin filtros)."""
        with self.bd.conexion().cursor() as cur:
            cur.execute(f"SELECT count(*) FROM {self.tabla}")
            return cur.fetchone()[0]

    def consultar(self, limite: int | None = None) -> list[dict]:
        """Trae una muestra de zapatos al azar para mostrar el catálogo.

        Args:
            limite: cuántos zapatos traer (por defecto `self.limite`, 20).

        Returns:
            Lista de productos (dicts) con sus columnas.
        """
        limite = self.limite if limite is None else int(limite)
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

        sql = f"""
            SELECT {columnas}
            FROM {self.tabla}
            ORDER BY random()
            LIMIT %s
        """

        with self.bd.conexion().cursor(row_factory=dict_row) as cur:
            cur.execute(sql, [limite])
            return cur.fetchall()
