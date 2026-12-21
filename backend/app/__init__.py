"""Fábrica de la aplicación."""

from flask import Flask


def create_app() -> Flask:
    """Crea la app y registra sus blueprints."""
    app = Flask(__name__)
    # Desarrollo: recarga las plantillas en cada petición, sin reiniciar.
    app.config["TEMPLATES_AUTO_RELOAD"] = True

    from app.blueprints.marcas import bp as marcas_bp

    app.register_blueprint(marcas_bp)

    return app
