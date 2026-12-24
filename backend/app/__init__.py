"""Fábrica de la aplicación."""

import os
from pathlib import Path

from flask import Flask


def create_app() -> Flask:
    """Crea la app y registra sus blueprints."""
    app = Flask(__name__)
    # Desarrollo: recarga las plantillas en cada petición, sin reiniciar.
    app.config["TEMPLATES_AUTO_RELOAD"] = True
    # Carpeta de imágenes del catálogo (data/images, con Docker: /app/data).
    app.config["DATA_DIR"] = str(Path(os.getenv("DATA_DIR", "../data")).resolve())
    # Jinja: fusiona argumentos de URL conservando los filtros activos.
    app.jinja_env.filters["dictmerge"] = lambda base, extra: {**base, **extra}

    from app.blueprints.catalogo import bp as catalogo_bp

    app.register_blueprint(catalogo_bp)

    return app
