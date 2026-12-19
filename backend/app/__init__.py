"""Application factory for the Stride frontend."""

from dotenv import load_dotenv
from flask import Flask

# Configuration comes straight from the environment (.env). Every module can
# read values with os.getenv(...) — e.g. QDRANT_URL, QDRANT_COLLECTION.
# Existing environment variables (e.g. docker-compose `environment`) win.
load_dotenv()


def create_app() -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.json.sort_keys = False

    from app.blueprints.catalogo import bp as catalogo_bp
    from app.blueprints.categoria import bp as categoria_bp
    from app.blueprints.detalle import bp as detalle_bp
    from app.blueprints.index import bp as index_bp
    from app.blueprints.search import bp as search_bp

    app.register_blueprint(index_bp)
    app.register_blueprint(catalogo_bp)
    app.register_blueprint(categoria_bp)
    app.register_blueprint(detalle_bp)
    app.register_blueprint(search_bp)

    return app
