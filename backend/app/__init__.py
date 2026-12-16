"""Application factory for the Stride API."""

from flask import Flask

from app.config import Config


def create_app(config_class: type[Config] = Config) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.json.sort_keys = False

    from app.blueprints.health import bp as health_bp
    from app.blueprints.index import bp as index_bp

    app.register_blueprint(index_bp)
    app.register_blueprint(health_bp)

    return app
