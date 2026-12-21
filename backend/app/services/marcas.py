"""Servicio de marcas: lógica de consulta, sin detalles de HTTP."""

from psycopg.rows import dict_row

from app.services.conexion import Conexion


class Marcas:
    """Catálogo de marcas leído de la tabla ``marca``."""

    def todas(self) -> list[dict]:
        """Devuelve todas las marcas (``id`` y ``nombre``), ordenadas por id.

        Abre una conexión nueva por consulta y la cierra al terminar.
        """
        servicio = Conexion()
        try:
            with servicio.conectar() as conexion:
                with conexion.cursor(row_factory=dict_row) as cursor:
                    cursor.execute("SELECT id, nombre FROM marca ORDER BY id")
                    return cursor.fetchall()
        finally:
            servicio.desconectar()
