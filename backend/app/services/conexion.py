"""Servicio de conexión a PostgreSQL: las credenciales vienen del .env."""

import os

import psycopg
from dotenv import load_dotenv
from psycopg import Connection

# Lee el .env del proyecto una sola vez, al importar este módulo.
# Las variables ya presentes en el entorno (p. ej. dentro de Docker) ganan.
load_dotenv()


class Conexion:
    """Conexión a la BD.

    Los atributos de clase son las credenciales: al definir la clase se
    toman directamente del .env, sin pasos intermedios.
    """

    host = os.getenv("POSTGRES_HOST", "localhost")
    puerto = int(os.getenv("POSTGRES_PORT", "5432"))
    usuario = os.getenv("POSTGRES_USER", "")
    contrasena = os.getenv("POSTGRES_PASSWORD", "")
    base_datos = os.getenv("POSTGRES_DB", "")

    def __init__(self) -> None:
        self._conexion: Connection | None = None

    def conectar(self) -> Connection:
        """Abre la conexión con las credenciales de la clase y la devuelve.

        Si ya hay una conexión abierta, la reutiliza.
        """
        if self._conexion is None or self._conexion.closed:
            self._conexion = psycopg.connect(
                host=self.host,
                port=self.puerto,
                user=self.usuario,
                password=self.contrasena,
                dbname=self.base_datos,
            )
        return self._conexion

    def desconectar(self) -> None:
        """Cierra la conexión si está abierta."""
        if self._conexion is not None and not self._conexion.closed:
            self._conexion.close()
        self._conexion = None
