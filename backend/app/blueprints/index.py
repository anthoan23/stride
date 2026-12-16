"""Server-rendered landing page."""

from flask import Blueprint, render_template

bp = Blueprint("index", __name__)


@bp.get("/")
def index() -> str:
    """Render the scaffold landing page."""
    return render_template("index.html")
