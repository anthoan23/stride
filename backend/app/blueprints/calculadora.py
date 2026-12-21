"""Blueprint de la calculadora: capa HTTP.

No contiene lógica de negocio: valida la entrada, delega la suma al
servicio y traduce el resultado (o el error) a HTTP.
"""

from flask import Blueprint, jsonify, render_template, request

from app.services.calculadora import Sumar

bp = Blueprint("calculadora", __name__)


@bp.get("/")
def index():
    """Página de la calculadora."""
    return render_template("index.html")


@bp.post("/api/sumar")
def api_sumar():
    """Suma dos números enviados como JSON ``{"a": ..., "b": ...}``."""
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return jsonify(error="Envía un objeto JSON con 'a' y 'b'."), 400

    try:
        resultado = Sumar(datos.get("a"), datos.get("b")).sumar()
    except TypeError as exc:
        return jsonify(error=str(exc)), 400

    return jsonify(resultado=resultado)
