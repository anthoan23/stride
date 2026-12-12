"""Health check endpoint."""

from flask import Blueprint, current_app, jsonify

bp = Blueprint("health", __name__, url_prefix="/api")


@bp.get("/health")
def health():
    """Return the service status."""
    return jsonify(
        {
            "status": "ok",
            "service": current_app.config["SERVICE_NAME"],
            "version": current_app.config["VERSION"],
            "env": current_app.config["APP_ENV"],
        }
    )
