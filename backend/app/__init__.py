"""Fábrica de la aplicación."""

from flask import Flask


def create_app() -> Flask:
    """Crea la app y registra sus blueprints."""
    app = Flask(__name__)
    # Desarrollo: recarga las plantillas en cada petición, sin reiniciar.
    app.config["TEMPLATES_AUTO_RELOAD"] = True

    from app.blueprints.calculadora import bp as calculadora_bp

    app.register_blueprint(calculadora_bp)

    return app
