"""Conexión a la base de datos del catálogo (Postgres).

Las credenciales se leen directamente del entorno (.env), con los mismos
valores por defecto que el servicio `db` de docker-compose. Si existe
`DATABASE_URL` (como la que inyecta el compose al contenedor de la API),
tiene prioridad sobre las credenciales por partes.
"""

from __future__ import annotations

import os

import psycopg


class ConectarBD:
    """Maneja la conexión a la base de datos del catálogo.

    Atributos (credenciales, leídas del .env):
        host:      servidor de Postgres (local: localhost, docker: db).
        port:      puerto del servicio (5432).
        user:      usuario de Postgres.
        password:  contraseña de Postgres.
        dbname:    nombre de la base de datos.
        url:       cadena de conexión completa opcional (DATABASE_URL).
    """

    def __init__(self) -> None:
        self.host = os.getenv("DB_HOST", "localhost")
        self.port = os.getenv("DB_PORT", "5432")
        self.user = os.getenv("POSTGRES_USER", "stride")
        self.password = os.getenv("POSTGRES_PASSWORD", "stride_demo")
        self.dbname = os.getenv("POSTGRES_DB", "stride")
        self.url = os.getenv("DATABASE_URL")
        self._conn: psycopg.Connection | None = None

    def conexion(self) -> psycopg.Connection:
        """Abre la conexión (si no estaba abierta) y la devuelve."""
        if self._conn is None or self._conn.closed:
            if self.url:
                self._conn = psycopg.connect(self.url)
            else:
                self._conn = psycopg.connect(
                    host=self.host,
                    port=self.port,
                    user=self.user,
                    password=self.password,
                    dbname=self.dbname,
                )
        return self._conn

    def deconexion(self) -> None:
        """Cierra la conexión si está abierta."""
        if self._conn is not None and not self._conn.closed:
            self._conn.close()
        self._conn = None
