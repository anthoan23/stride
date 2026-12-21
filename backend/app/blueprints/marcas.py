"""Blueprint de marcas: capa HTTP.

No contiene lógica de negocio ni SQL: expone la página, pide los datos
al servicio y traduce el resultado (o el error) a HTTP.
"""

import psycopg
from flask import Blueprint, jsonify, render_template

from app.services.marcas import Marcas

bp = Blueprint("marcas", __name__)


@bp.get("/")
def index():
    """Página con el botón para listar las marcas."""
    return render_template("index.html")


@bp.get("/api/marcas")
def api_marcas():
    """Devuelve todas las marcas registradas en la base de datos."""
    try:
        return jsonify(marcas=Marcas().todas())
    except psycopg.Error as exc:
        # Cualquier fallo de BD (conexión, tabla ausente, permisos…) responde
        # JSON limpio; nunca un 500 crudo.
        return jsonify(error="No se pudo consultar la base de datos.", detalle=str(exc)), 503
