"""Server-rendered pages used as a smoke test."""

from flask import Blueprint, render_template

bp = Blueprint("pages", __name__)


@bp.get("/")
def index() -> str:
    """Render the scaffold landing page."""
    return render_template("index.html")
